const mockPrisma = {
  scan: {
    findMany: jest.fn(),
    update: jest.fn(),
  },
  report: {
    findMany: jest.fn(),
    update: jest.fn(),
  },
};

const mockAuditLog = jest.fn().mockResolvedValue(undefined);
const mockCreateFHIRImagingStudy = jest.fn();
const mockCreateFHIRDiagnosticReport = jest.fn();

jest.mock('../utils/prismaClient', () => ({ prisma: mockPrisma }));
jest.mock('../utils/audit', () => ({ auditLog: mockAuditLog }));
jest.mock('../utils/logger', () => ({
  logger: { info: jest.fn(), warn: jest.fn(), error: jest.fn() },
}));
jest.mock('../services/fhirService', () => ({
  createFHIRImagingStudy: (...args: any[]) => mockCreateFHIRImagingStudy(...args),
  createFHIRDiagnosticReport: (...args: any[]) => mockCreateFHIRDiagnosticReport(...args),
}));

import { FHIRSyncWorker } from '../services/fhirSyncWorker';

describe('FHIRSyncWorker', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('retries approved reports missing fhirDiagnosticReportId and persists returned ID', async () => {
    mockPrisma.scan.findMany.mockResolvedValue([]);
    mockPrisma.report.findMany.mockResolvedValue([
      {
        id: 'rep-1',
        tenantId: 'tenant-1',
        status: 'approved',
        fhirDiagnosticReportId: null,
        scan: { id: 'scan-1', patient: { fhirId: 'pat-1' } },
      },
    ]);
    mockCreateFHIRDiagnosticReport.mockResolvedValue('fhir-diag-999');
    mockPrisma.report.update.mockResolvedValue({});

    await FHIRSyncWorker.getInstance().processPendingSyncs();

    expect(mockPrisma.report.findMany).toHaveBeenCalledWith(
      expect.objectContaining({
        where: { status: 'approved', fhirDiagnosticReportId: null },
      })
    );
    expect(mockCreateFHIRDiagnosticReport).toHaveBeenCalledTimes(1);
    expect(mockPrisma.report.update).toHaveBeenCalledWith({
      where: { id: 'rep-1' },
      data: { fhirDiagnosticReportId: 'fhir-diag-999' },
    });
    expect(mockAuditLog).toHaveBeenCalledWith(
      expect.objectContaining({
        action: 'FHIR_SYNC_REPORT',
        entityId: 'rep-1',
        metadata: { fhirId: 'fhir-diag-999' },
      })
    );
  });
});
