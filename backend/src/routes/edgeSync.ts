import { Router, Request, Response, NextFunction } from 'express';
import { authenticate, authorize } from '../middleware/auth';
import { idempotent } from '../middleware/idempotency';
import { prisma } from '../config/database';
import { AppError } from '../utils/AppError';

const router = Router();

/**
 * POST /api/v1/edge-sync/sync
 * Receives batched local scan metadata from an edge node.
 * Enterprise-safe baseline: authenticated, tenant-scoped, idempotent, no clinical auto-clearance.
 * FEASIBILITY ON PUBLIC DATA. NOT CLINICAL EVIDENCE.
 */
router.post('/sync',
  authenticate,
  authorize('admin', 'superadmin', 'technician'),
  idempotent,
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { edgeDeviceId, scans } = req.body;
      const tenantId = req.user?.tenantId;
      if (!tenantId) throw new AppError('Tenant context required', 401);
      if (!edgeDeviceId || !Array.isArray(scans) || scans.length === 0) {
        throw new AppError('edgeDeviceId and non-empty scans array are required', 400);
      }
      if (scans.length > 500) throw new AppError('Batch too large (max 500 scans)', 400);

      await prisma.edgeDevice.upsert({
        where: { deviceId: String(edgeDeviceId) },
        update: { status: 'online', lastHeartbeat: new Date(), totalSyncedScans: { increment: scans.length }, tenantId },
        create: {
          deviceId: String(edgeDeviceId),
          deviceName: `Edge Node ${String(edgeDeviceId).slice(0, 8)}`,
          tenantId,
          status: 'online',
          totalSyncedScans: scans.length,
        },
      });

      const syncedIds: string[] = [];
      const skippedIds: string[] = [];

      for (const edgeScan of scans) {
        const accessionNumber = typeof edgeScan?.accessionNumber === 'string' ? edgeScan.accessionNumber : undefined;
        const dicomInstanceUid = typeof edgeScan?.dicomInstanceUid === 'string' ? edgeScan.dicomInstanceUid : undefined;
        const dedupe = [accessionNumber ? { accessionNumber } : null, dicomInstanceUid ? { dicomInstanceUid } : null].filter(Boolean) as any[];
        if (dedupe.length === 0) {
          skippedIds.push(String(edgeScan?.localId || 'unknown'));
          continue;
        }
        const existing = await prisma.scan.findFirst({ where: { tenantId, OR: dedupe } });
        if (existing) { skippedIds.push(String(edgeScan?.localId || accessionNumber || dicomInstanceUid)); continue; }

        const patientMrn = typeof edgeScan?.patientMrn === 'string' && edgeScan.patientMrn.trim() ? edgeScan.patientMrn.trim() : null;
        if (!patientMrn) { skippedIds.push(String(edgeScan?.localId || 'missing-mrn')); continue; }
        const patient = await prisma.patient.findFirst({ where: { tenantId, mrn: patientMrn } });
        if (!patient) { skippedIds.push(String(edgeScan?.localId || patientMrn)); continue; } // do not create fake patient/user records

        await prisma.scan.create({
          data: {
            tenantId,
            patientId: patient.id,
            modality: typeof edgeScan?.modality === 'string' ? edgeScan.modality : 'CT',
            bodyPart: typeof edgeScan?.bodyPart === 'string' ? edgeScan.bodyPart : 'Unspecified',
            priority: typeof edgeScan?.priority === 'string' ? edgeScan.priority : 'ROUTINE',
            accessionNumber,
            dicomInstanceUid,
            origin: 'edge',
            status: 'pending', // queued for normal pipeline; no autonomous clearance
          }
        });
        syncedIds.push(String(edgeScan?.localId || accessionNumber || dicomInstanceUid || 'synced'));
      }

      await prisma.edgeSyncLog.create({
        data: {
          edgeDeviceId: String(edgeDeviceId),
          scansUploaded: syncedIds.length,
          status: syncedIds.length > 0 ? 'success' : 'partial',
        }
      });

      res.json({
        message: 'Edge batch sync accepted for normal pipeline processing.',
        syncedCount: syncedIds.length,
        skippedCount: skippedIds.length,
        syncedIds,
        skippedIds,
      });
    } catch (err) { next(err); }
  }
);

/**
 * POST /api/v1/edge-sync/preprocessed
 * Stores edge pre-processing hints. Does not mark scans clinically complete.
 */
router.post('/preprocessed',
  authenticate,
  authorize('admin', 'superadmin', 'technician'),
  idempotent,
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { scans, edgeDeviceId, siteId } = req.body;
      const tenantId = req.user?.tenantId;
      if (!tenantId) throw new AppError('Tenant context required', 401);
      if (!Array.isArray(scans) || scans.length === 0) throw new AppError('scans array is required', 400);
      if (scans.length > 500) throw new AppError('Batch too large (max 500 scans)', 400);

      const { EdgeAIBridge } = await import('../services/edgeAIBridge');
      const bridge = new EdgeAIBridge(prisma);
      const result = await bridge.batchProcess(
        scans.map((s: Record<string, unknown>) => ({
          scanId: String(s.scanId || ''),
          siteId: String(s.siteId || siteId || ''),
          tenantId,
          edgeDeviceId: String(edgeDeviceId || ''),
          modality: String(s.modality || 'Unknown'),
          bodyPart: typeof s.bodyPart === 'string' ? s.bodyPart : undefined,
          storageUrl: typeof s.storageUrl === 'string' ? s.storageUrl : undefined,
          priority: typeof s.priority === 'string' ? s.priority : undefined,
          edgePreProcessing: (s.edgePreProcessing as Record<string, unknown>) || {},
          offlineQueued: Boolean(s.offlineQueued),
        })).filter((s) => s.scanId)
      );

      return res.json({ message: 'Edge pre-processed scans accepted', acceptedCount: result.accepted, rejectedCount: result.rejected, scanIds: result.scanIds });
    } catch (err) { next(err); }
  }
);

router.get('/config', authenticate, authorize('admin', 'superadmin', 'technician'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const siteId = String(req.query.siteId || '');
    if (!siteId) throw new AppError('siteId query param required', 400);
    const tenantId = req.user?.tenantId;
    const site = await prisma.edgeSite.findFirst({ where: { siteId, ...(tenantId && req.user?.role !== 'superadmin' ? { tenantId } : {}) } });
    if (!site) throw new AppError('Site not found', 404);
    return res.json({
      siteId: site.siteId,
      supportedModalities: site.supportedModalities,
      enabledFeatures: site.enabledFeatures,
      maxOfflineQueueSizeMB: site.maxOfflineQueueSizeMB,
      heartbeatIntervalSec: site.heartbeatIntervalSec,
      aiModels: { quality: { version: '1.0.0', sha256: 'pending' }, triage: { version: '1.0.0', sha256: 'pending' } },
    });
  } catch (err) { next(err); }
});

router.get('/status/:siteId', authenticate, authorize('admin', 'superadmin', 'technician'), async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { siteId } = req.params;
    const tenantId = req.user?.tenantId;
    const site = await prisma.edgeSite.findFirst({ where: { siteId, ...(tenantId && req.user?.role !== 'superadmin' ? { tenantId } : {}) } });
    const recentScans = await prisma.edgePreProcessing.count({ where: { siteId, createdAt: { gte: new Date(Date.now() - 24 * 60 * 60 * 1000) } } });
    return res.json({
      siteId,
      status: site?.status ?? 'unknown',
      totalScansProcessed: site?.totalScansProcessed ?? 0,
      scansLast24h: recentScans,
      lastHeartbeat: site?.lastHeartbeat?.toISOString() ?? null,
      totalDevices: site?.totalDevices ?? 0,
    });
  } catch (err) { next(err); }
});

export default router;
