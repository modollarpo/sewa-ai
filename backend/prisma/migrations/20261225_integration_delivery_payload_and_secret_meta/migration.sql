-- Encrypted replay payload + non-secret rotation metadata for tenant integrations
ALTER TABLE "Tenant"
  ADD COLUMN IF NOT EXISTS "integrationSecretsMeta" JSONB;

ALTER TABLE "IntegrationDelivery"
  ADD COLUMN IF NOT EXISTS "payloadEncrypted" TEXT;
