import { nextRetryAt, recordIntegrationDelivery } from '../services/integrationDeliveryService';

const mockCreate = jest.fn();
const mockFindFirst = jest.fn();
jest.mock('../utils/prismaClient', () => ({ prisma: { integrationDelivery: { create: (...a:any[])=>mockCreate(...a), findFirst: (...a:any[])=>mockFindFirst(...a), update: jest.fn() } } }));
jest.mock('../utils/logger', () => ({ logger: { info: jest.fn(), warn: jest.fn(), error: jest.fn() } }));

describe('integrationDeliveryService', () => {
  beforeEach(() => { jest.clearAllMocks(); mockFindFirst.mockResolvedValue(null); mockCreate.mockImplementation(async ({data}:any)=>({id:'d1', ...data})); });

  it('computes retry schedule in future', () => {
    const d = nextRetryAt(2);
    expect(d).toBeInstanceOf(Date);
    expect(d!.getTime()).toBeGreaterThan(Date.now());
  });

  it('marks failed delivery as retrying with nextRetryAt', async () => {
    const row = await recordIntegrationDelivery({ tenantId:'t1', type:'HL7_ORU', status:'failed', requestId:'r1', payload:{a:1}, lastError:'boom' } as any);
    expect(mockCreate).toHaveBeenCalled();
    const data = mockCreate.mock.calls[0][0].data;
    expect(data.status).toBe('retrying');
    expect(data.nextRetryAt).toBeInstanceOf(Date);
    expect(data.payloadHash).toBeTruthy();
  });

  it('dedupes identical success by request/payload hash', async () => {
    mockFindFirst.mockResolvedValue({ id:'existing', status:'success' });
    const row = await recordIntegrationDelivery({ tenantId:'t1', type:'FHIR_DIAGNOSTIC_REPORT', status:'success', requestId:'r1', payload:{x:1} } as any);
    expect(row.id).toBe('existing');
    expect(mockCreate).not.toHaveBeenCalled();
  });
});
