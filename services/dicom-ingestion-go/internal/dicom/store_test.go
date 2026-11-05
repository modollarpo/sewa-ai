package dicom

import (
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/pem"
	"math/big"
	"net"
	"testing"
	"time"
)

func TestCStoreSCP_PlainStartStop(t *testing.T) {
	scp := NewCStoreSCP("SEWA_TEST", func(rawData []byte, sourceAET string) error {
		return nil
	})

	err := scp.Start("127.0.0.1:0")
	if err != nil {
		t.Fatalf("Failed to start SCP: %v", err)
	}
	defer scp.Stop()

	if scp.IsTLS() {
		t.Errorf("Expected IsTLS to be false for plain listener")
	}
}

func TestCStoreSCP_AEWhitelisting(t *testing.T) {
	scp := NewCStoreSCP("SEWA_TEST", func(rawData []byte, sourceAET string) error {
		return nil
	})

	scp.SetAllowedAETitles([]string{"TRUST_PACS_1", "SECTRA_VNA"})
	scp.SetTenantMap("default-tenant", map[string]string{
		"TRUST_PACS_1": "tenant-trust-01",
		"SECTRA_VNA":   "tenant-trust-02",
	})

	if !scp.allowedAETs["TRUST_PACS_1"] {
		t.Errorf("Expected TRUST_PACS_1 to be allowed")
	}
	if !scp.allowedAETs["SECTRA_VNA"] {
		t.Errorf("Expected SECTRA_VNA to be allowed")
	}
	if scp.allowedAETs["ROGUE_PACS"] {
		t.Errorf("Expected ROGUE_PACS to not be allowed")
	}
}

func TestCStoreSCP_TLSStartStop(t *testing.T) {
	// Generate in-memory self-signed TLS cert for testing
	priv, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		t.Fatalf("Failed to generate RSA key: %v", err)
	}

	template := x509.Certificate{
		SerialNumber: big.NewInt(1),
		Subject: pkix.Name{
			Organization: []string{"SEWA Test Hospital"},
		},
		NotBefore: time.Now(),
		NotAfter:  time.Now().Add(time.Hour),
		KeyUsage:  x509.KeyUsageKeyEncipherment | x509.KeyUsageDigitalSignature,
		ExtKeyUsage: []x509.ExtKeyUsage{
			x509.ExtKeyUsageServerAuth,
		},
		IPAddresses: []net.IP{net.ParseIP("127.0.0.1")},
	}

	certDER, err := x509.CreateCertificate(rand.Reader, &template, &template, &priv.PublicKey, priv)
	if err != nil {
		t.Fatalf("Failed to create certificate: %v", err)
	}

	certPEM := pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: certDER})
	keyPEM := pem.EncodeToMemory(&pem.Block{Type: "RSA PRIVATE KEY", Bytes: x509.MarshalPKCS1PrivateKey(priv)})

	tlsCert, err := tls.X509KeyPair(certPEM, keyPEM)
	if err != nil {
		t.Fatalf("Failed to parse X509 key pair: %v", err)
	}

	tlsConfig := &tls.Config{
		Certificates: []tls.Certificate{tlsCert},
		MinVersion:   tls.VersionTLS12,
	}

	scp := NewCStoreSCP("SEWA_TLS_TEST", func(rawData []byte, sourceAET string) error {
		return nil
	})

	err = scp.StartTLS("127.0.0.1:0", tlsConfig)
	if err != nil {
		t.Fatalf("Failed to start TLS SCP: %v", err)
	}
	defer scp.Stop()

	if !scp.IsTLS() {
		t.Errorf("Expected IsTLS to be true for TLS listener")
	}
}
