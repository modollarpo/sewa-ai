import net from 'net';
import { resolveMllpTarget, sendHL7ORU } from '../services/hl7Service';

describe('HL7 MLLP per-tenant routing and wire test', () => {
  it('parses host:port and mllp://host:port endpoints cleanly', () => {
    expect(resolveMllpTarget('tie.nhs.local:2580')).toEqual({ host: 'tie.nhs.local', port: 2580 });
    expect(resolveMllpTarget('mllp://10.20.30.40:3000')).toEqual({ host: '10.20.30.40', port: 3000 });
    const fallback = resolveMllpTarget(null);
    expect(fallback.host).toBeTruthy();
    expect(fallback.port).toBeGreaterThan(0);
  });

  it('sends ORU^R01 over MLLP TCP to tenant endpoint and receives MSA|AA ACK', async () => {
    const receivedMessages: string[] = [];

    const server = net.createServer((socket) => {
      const chunks: Uint8Array[] = [];
      socket.on('data', (data) => {
        chunks.push(new Uint8Array(data));
        const buf = Buffer.concat(chunks);
        const endIdx = buf.indexOf(new Uint8Array([0x1c, 0x0d]));
        if (endIdx !== -1 && buf[0] === 0x0b) {
          const msg = buf.slice(1, endIdx).toString('utf8');
          receivedMessages.push(msg);
          const ack = Buffer.concat([
            new Uint8Array([0x0b]),
            new Uint8Array(Buffer.from('MSH|^~\\&|EHR|HOSPITAL|SEWA_AI|SEWA_AI|202612171200||ACK|1|P|2.5\rMSA|AA|1', 'utf8')),
            new Uint8Array([0x1c, 0x0d]),
          ]);
          socket.write(new Uint8Array(ack));
        }
      });
    });

    await new Promise<void>((resolve) => server.listen(0, '127.0.0.1', () => resolve()));
    const address = server.address() as net.AddressInfo;

    try {
      const msgId = await sendHL7ORU({
        scanId: 'scan-hl7-1',
        modality: 'CT',
        bodyPart: 'Head',
        finding: 'ICH',
        confidence: 0.94,
        impression: 'Right basal ganglia haemorrhage.',
        patient: { mrn: 'NHS998877', user: { firstName: 'John', lastName: 'Smith' } },
        tenant: { hl7Endpoint: `127.0.0.1:${address.port}` },
      });

      expect(msgId).toBeTruthy();
      expect(receivedMessages).toHaveLength(1);
      expect(receivedMessages[0]).toContain('ORU^R01');
      expect(receivedMessages[0]).toContain('NHS998877');
      expect(receivedMessages[0]).toContain('AI_FINDING^AI Primary Finding^SEWA||ICH');
      expect(receivedMessages[0]).toContain('Right basal ganglia haemorrhage.');
    } finally {
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  });
});
