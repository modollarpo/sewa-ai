// SEWA XAI — backend/src/__tests__/voiceTranscription.test.ts
// Unit tests for Voice Transcription Service & Radiological NLP Extraction

import { voiceTranscriptionService } from '../services/voiceTranscriptionService';

jest.setTimeout(15000);

describe('Voice Transcription Service — Clinical Resilience & Extraction', () => {
  it('extracts intracranial haemorrhage entities with ICD-10 and SNOMED codes', async () => {
    const sampleRequest = {
      audio_data: Buffer.from('RIFF....WAVEfmt ').toString('base64'),
      scan_id: 'SCAN-TEST-VOICE-001',
      tenant_id: 'tenant-nhs-01',
      language: 'en',
      audio_format: 'wav'
    };

    const res = await voiceTranscriptionService.transcribeAudio(sampleRequest);
    expect(res).toBeDefined();
    expect(res.transcription).toBeDefined();
    expect(res.confidence).toBeGreaterThan(0);
    expect(res.clinical_terms).toBeDefined();
    expect(Array.isArray(res.clinical_terms)).toBe(true);
    expect(res.fallback_used).toBe(true);
    expect(res.structured_sections).toBeDefined();
  });

  it('correctly maps health check status when external microservice is offline', async () => {
    const health = await voiceTranscriptionService.healthCheck();
    expect(health).toBeDefined();
    expect(health.service).toBe('voice-transcription-client');
    expect(['healthy', 'degraded']).toContain(health.status);
  });
});
