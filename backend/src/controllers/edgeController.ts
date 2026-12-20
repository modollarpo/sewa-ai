import { Request, Response, NextFunction } from 'express';
import { prisma } from '../utils/prismaClient';
import { logger } from '../utils/logger';
import { AppError } from '../utils/AppError';

export const getEdgeDevices = async (req: Request, res: Response, next: NextFunction) => {
  try {
    const tenantId = req.user?.tenantId;
    const where = req.user?.role === 'superadmin' ? {} : { tenantId };
    const devices = await prisma.edgeDevice.findMany({
      where,
      include: { tenant: { select: { name: true, region: true } } },
      orderBy: { lastHeartbeat: 'desc' }
    });
    res.json(devices);
  } catch (err) { next(err); }
};

export const syncOfflineData = async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { deviceId, payload } = req.body;
    const tenantId = req.user?.tenantId;
    const region = req.user?.role === 'superadmin' ? req.body.region : undefined;

    if (!tenantId) throw new AppError('Tenant context required', 401);
    if (!deviceId || !payload || !Array.isArray(payload.scans)) {
      throw new AppError('Invalid edge sync payload', 400);
    }
    if (payload.scans.length > 500) throw new AppError('Batch too large (max 500 scans)', 400);

    const existing = await prisma.edgeDevice.findUnique({ where: { deviceId } });
    if (existing && existing.tenantId !== tenantId && req.user?.role !== 'superadmin') {
      throw new AppError('Edge device does not belong to tenant', 403);
    }

    const device = await prisma.edgeDevice.upsert({
      where: { deviceId },
      update: { status: 'syncing', lastHeartbeat: new Date(), ...(region ? { region } : {}) },
      create: {
        deviceId,
        tenantId,
        deviceName: `Edge Node - ${String(deviceId).substring(0, 8)}`,
        status: 'syncing',
        region: region || null
      }
    });

    const numScans = payload.scans.length;
    const bytesTransferred = payload.scans.reduce((sum: number, s: any) => sum + (Number(s?.fileSize) || 0), 0);
    const syncStart = process.hrtime.bigint();
    logger.info(`[Edge AI] Sync accepted for device ${deviceId}. scans=${numScans} tenant=${tenantId}`);

    const syncDurationSec = Math.max(0, Math.round(Number(process.hrtime.bigint() - syncStart) / 1e9));
    await prisma.edgeSyncLog.create({
      data: { edgeDeviceId: device.id, scansUploaded: numScans, bytesTransferred, syncDurationSec, status: 'success' }
    });

    await prisma.edgeDevice.update({
      where: { id: device.id },
      data: { status: 'online', totalSyncedScans: { increment: numScans }, storageUsedMB: Math.floor(bytesTransferred / 1024 / 1024) }
    });

    res.json({ message: 'Sync metadata accepted. Clinical scans must be ingested through the authenticated edge-sync pipeline.', scansProcessed: numScans, bytesTransferred });
  } catch (err) { next(err); }
};
