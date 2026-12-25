import { runIntegrationValidation } from '../services/integrationValidationService';

jest.mock('../services/fhirService', () => ({ checkFHIRHealth: jest.fn().mockResolvedValue({ reachable: true }) }));
jest.mock('../services/hl7Service', () => ({ checkHL7Health: jest.fn().mockResolvedValue({ reachable: true }) }));
jest.mock('net', () => ({ Socket: jest.fn() }));

describe('integrationValidationService', () => {
  it('returns schema checks and configured status for DICOMweb PACS', async () => {
    const out = await runIntegrationValidation({ profile:'generic', target:'all', tenant:{ fhirBaseUrl:'https://fhir.example/fhir', hl7Endpoint:'hl7.example:2575', pacsEndpoint:'https://pacs.example/dicom-web' }, fhirAuth:{mode:'none'} as any, pacsAuthMode:'bearer', hl7Tls:true, hl7ExpectAck:true });
    expect(out.checks.length).toBe(3);
    const pacs = out.checks.find(c=>c.target==='pacs') as any;
    expect(pacs.status).toBe('configured');
    expect(pacs.schemaOk).toBe(true);
    const fhir = out.checks.find(c=>c.target==='fhir') as any;
    expect(fhir.ok).toBe(true);
  });

  it('flags missing endpoints', async () => {
    const out = await runIntegrationValidation({ profile:'nhs_england', target:'all', tenant:{}, fhirAuth:null, pacsAuthMode:'none' });
    expect(out.ok).toBe(false);
    expect(out.checks.every(c=>c.status==='not_configured')).toBe(true);
  });
});
