-- Tenant integration configuration/auth (encrypted at rest) + delivery audit/retry
ALTER TABLE "Tenant"
  ADD COLUMN IF NOT EXISTS "fhirAuthEncrypted" TEXT,
  ADD COLUMN IF NOT EXISTS "pacsAuthEncrypted" TEXT,
  ADD COLUMN IF NOT EXISTS "hl7ConfigEncrypted" TEXT;

CREATE TABLE IF NOT EXISTS "IntegrationDelivery" (
  "id" TEXT NOT NULL,
  "tenantId" TEXT NOT NULL,
  "type" TEXT NOT NULL,
  "status" TEXT NOT NULL DEFAULT 'pending',
  "target" TEXT,
  "payloadHash" TEXT,
  "requestId" TEXT,
  "externalId" TEXT,
  "attempts" INTEGER NOT NULL DEFAULT 0,
  "lastError" TEXT,
  "lastAttemptAt" TIMESTAMP(3),
  "nextRetryAt" TIMESTAMP(3),
  "scanId" TEXT,
  "reportId" TEXT,
  "metadata" JSONB,
  "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
  "updatedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT "IntegrationDelivery_pkey" PRIMARY KEY ("id"),
  CONSTRAINT "IntegrationDelivery_tenantId_fkey" FOREIGN KEY ("tenantId") REFERENCES "Tenant"("id") ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE INDEX IF NOT EXISTS "IntegrationDelivery_tenantId_type_status_idx" ON "IntegrationDelivery"("tenantId", "type", "status");
CREATE INDEX IF NOT EXISTS "IntegrationDelivery_tenantId_createdAt_idx" ON "IntegrationDelivery"("tenantId", "createdAt");
CREATE INDEX IF NOT EXISTS "IntegrationDelivery_scanId_idx" ON "IntegrationDelivery"("scanId");
CREATE INDEX IF NOT EXISTS "IntegrationDelivery_reportId_idx" ON "IntegrationDelivery"("reportId");
CREATE INDEX IF NOT EXISTS "IntegrationDelivery_nextRetryAt_idx" ON "IntegrationDelivery"("nextRetryAt");
