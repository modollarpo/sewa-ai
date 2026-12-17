const mockPrisma = {
  scan: {
    findMany: jest.fn(),
    count: jest.fn(),
  },
};

const mockRedis = {
  get: jest.fn().mockResolvedValue(null),
  setex: jest.fn().mockResolvedValue('OK'),
};

jest.mock('../utils/prismaClient', () => ({ prisma: mockPrisma }));
jest.mock('../config/redis', () => ({ redisClient: mockRedis }));
jest.mock('../utils/audit', () => ({ auditLog: jest.fn().mockResolvedValue(undefined) }));
jest.mock('../utils/logger', () => ({
  logger: { info: jest.fn(), warn: jest.fn(), error: jest.fn() },
}));
jest.mock('../services/storageService', () => ({
  uploadFile: jest.fn(),
  getSasUrl: jest.fn(),
  downloadBlob: jest.fn(),
}));
jest.mock('../services/aiService', () => ({
  enqueueScanProcessing: jest.fn(),
}));
jest.mock('../services/scanQueue', () => ({
  enqueueScanProcessing: jest.fn(),
  scanQueue: {},
}));
jest.mock('../services/scanQueueBridge', () => ({
  enqueueViaGoOrBullMQ: jest.fn(),
}));
jest.mock('../services/hl7Service', () => ({
  sendHL7ORM: jest.fn(),
}));
jest.mock('../services/fhirService', () => ({
  createFHIRImagingStudy: jest.fn(),
}));
jest.mock('../index', () => ({
  io: { to: jest.fn(() => ({ emit: jest.fn() })) },
}));
jest.mock('../services/socketService', () => ({
  io: { to: jest.fn(() => ({ emit: jest.fn() })) },
}));
jest.mock('../services/notifications/notificationService', () => ({
  notificationService: { sendCriticalResult: jest.fn() },
}));

import { getWorklist, sortWorklistScans, worklistRank } from '../controllers/scanController';

describe('Worklist prioritisation & re-ordering', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    mockRedis.get.mockResolvedValue(null);
  });

  it('ranks CRITICAL/STAT ahead of URGENT ahead of ROUTINE/NORMAL (not alphabetical)', () => {
    const routineEarly = { id: 's-routine', priority: 'ROUTINE', urgency: 'NORMAL', receivedAt: new Date('2026-12-17T08:00:00Z') };
    const urgentMid = { id: 's-urgent', priority: 'URGENT', urgency: 'URGENT', receivedAt: new Date('2026-12-17T09:00:00Z') };
    const statLate = { id: 's-stat', priority: 'STAT', urgency: 'CRITICAL', receivedAt: new Date('2026-12-17T10:00:00Z') };
    const routineWithAiCritical = {
      id: 's-ai-crit',
      priority: 'ROUTINE',
      urgency: 'CRITICAL',
      receivedAt: new Date('2026-12-17T11:00:00Z'),
      aiResult: { urgency: 'CRITICAL' },
    };

    expect(worklistRank(statLate)).toBe(0);
    expect(worklistRank(routineWithAiCritical)).toBe(0);
    expect(worklistRank(urgentMid)).toBe(1);
    expect(worklistRank(routineEarly)).toBe(2);

    const sorted = sortWorklistScans([routineEarly, urgentMid, routineWithAiCritical, statLate]);
    expect(sorted.map((s) => s.id)).toEqual(['s-stat', 's-ai-crit', 's-urgent', 's-routine']);
  });

  it('getWorklist returns worklist ordered by clinical priority + AI urgency', async () => {
    mockPrisma.scan.findMany.mockResolvedValue([
      { id: '1', priority: 'ROUTINE', urgency: 'NORMAL', receivedAt: new Date('2026-12-17T08:00:00Z') },
      { id: '2', priority: 'URGENT', urgency: 'URGENT', receivedAt: new Date('2026-12-17T08:30:00Z') },
      { id: '3', priority: 'ROUTINE', urgency: 'CRITICAL', receivedAt: new Date('2026-12-17T09:00:00Z'), aiResult: { urgency: 'CRITICAL' } },
    ]);
    mockPrisma.scan.count.mockResolvedValue(3);

    const req: any = { user: { tenantId: 't1', role: 'radiologist' }, query: {} };
    const res: any = { json: jest.fn() };
    const next = jest.fn();

    await getWorklist(req, res, next);

    expect(next).not.toHaveBeenCalled();
    const payload = res.json.mock.calls[0][0];
    expect(payload.scans.map((s: any) => s.id)).toEqual(['3', '2', '1']);
  });
});
