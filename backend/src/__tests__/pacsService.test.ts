const mockPost = jest.fn();

jest.mock('axios', () => ({
  __esModule: true,
  default: { post: (...args: any[]) => mockPost(...args) },
  post: (...args: any[]) => mockPost(...args),
}));

import { buildDicomBasicTextSR, resolvePacsStowUrl, sendDicomSRToPacs } from '../services/pacsService';

describe('pacsService — DICOM SR & STOW-RS write-back', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('builds a valid DICOM Part 10 Basic Text SR buffer with VERIFIED and COMPLETE flags', () => {
    const { buffer, sopInstanceUid } = buildDicomBasicTextSR({
      reportId: 'rep-100',
      studyInstanceUid: '1.2.840.113619.2.55.3.604688119.868.123456',
      patientId: 'NHS123456',
      patientName: 'Smith^John',
      impression: 'Acute right basal ganglia ICH.',
      primaryFinding: 'ICH',
      confidence: 0.94,
    });

    expect(sopInstanceUid.startsWith('2.25.')).toBe(true);
    expect(buffer.slice(128, 132).toString('ascii')).toBe('DICM');
    const text = buffer.toString('utf8');
    expect(text).toContain('1.2.840.10008.5.1.4.1.1.88.11');
    expect(text).toContain('COMPLETE');
    expect(text).toContain('VERIFIED');
    expect(text).toContain('Acute right basal ganglia ICH.');
    expect(text).toContain('AI Finding: ICH (94.0%)');
  });

  it('returns null without network call when no STOW-RS URL is configured', async () => {
    expect(resolvePacsStowUrl(null)).toBeNull();
    expect(resolvePacsStowUrl('pacs.hospital.local:104')).toBeNull();

    const result = await sendDicomSRToPacs(
      { id: 'rep-1', summary: 'Normal' },
      { id: 'scan-1', tenant: { pacsEndpoint: null } }
    );
    expect(result).toBeNull();
    expect(mockPost).not.toHaveBeenCalled();
  });

  it('posts multipart/related application/dicom payload to tenant STOW-RS /studies endpoint', async () => {
    mockPost.mockResolvedValue({ status: 200, data: {} });

    const sopUid = await sendDicomSRToPacs(
      { id: 'rep-2', summary: 'Acute ICH confirmed.', signedAt: new Date('2026-12-17T12:00:00Z') },
      {
        id: 'scan-2',
        dicomStudyUid: '1.2.3.4.5.6',
        patient: { mrn: 'NHS555', user: { firstName: 'Jane', lastName: 'Doe' } },
        aiResult: { primaryFinding: 'ICH', confidence: 0.91 },
        tenant: { pacsEndpoint: 'https://pacs.nhs.local/dicomweb/' },
      }
    );

    expect(sopUid).toBeTruthy();
    expect(mockPost).toHaveBeenCalledTimes(1);
    const [url, body, opts] = mockPost.mock.calls[0];
    expect(url).toBe('https://pacs.nhs.local/dicomweb/studies');
    expect(opts.headers['Content-Type']).toMatch(/^multipart\/related; type="application\/dicom"; boundary=sewa_stow_/);
    expect(Buffer.isBuffer(body)).toBe(true);
    expect(body.includes(Buffer.from('DICM', 'ascii'))).toBe(true);
  });
});
