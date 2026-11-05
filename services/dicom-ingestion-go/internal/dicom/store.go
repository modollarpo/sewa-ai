// Package dicom provides DICOM C-STORE SCP implementation.
// Implements minimal Association negotiation + P-DATA-TF reception
// using the standard DICOM PDU format (PS3.8) with dual plain TCP & TLS support.
package dicom

import (
	"bytes"
	"crypto/tls"
	"encoding/binary"
	"fmt"
	"io"
	"net"
	"strings"
	"sync"
	"time"
)

// PDU types
const (
	pduAssociateRQ = 0x01
	pduAssociateAC = 0x02
	pduAssociateRJ = 0x03
	pduDataTF      = 0x04
	pduReleaseRQ   = 0x05
	pduReleaseRP   = 0x06
)

// Association Rejection Reasons (PS3.8 Table 9-21)
const (
	RejectResultPermanent = 0x01
	RejectResultTransient = 0x02

	RejectSourceUser          = 0x01
	RejectSourceProviderACSE  = 0x02
	RejectSourceProviderPres  = 0x03

	RejectReasonNoReasonGiven                 = 0x01
	RejectReasonAppCtxNotSupported            = 0x02
	RejectReasonCallingAENotRecognized        = 0x03
	RejectReasonCalledAENotRecognized         = 0x07
)

// CStoreHandler is called when a complete DICOM instance is received via C-STORE.
type CStoreHandler func(rawData []byte, sourceAET string) error

// CStoreTenantHandler is called with the resolved tenant ID based on Calling AE title.
type CStoreTenantHandler func(rawData []byte, sourceAET string, tenantID string) error

// CStoreSCP implements a DICOM C-STORE Service Class Provider supporting plain TCP and TLS.
type CStoreSCP struct {
	aeTitle       string
	handler       CStoreHandler
	tenantHandler CStoreTenantHandler
	allowedAETs   map[string]bool
	aetTenantMap  map[string]string
	defaultTenant string
	listener      net.Listener
	isTLS         bool
	wg            sync.WaitGroup
	done          chan struct{}
}

// NewCStoreSCP creates a new C-STORE SCP.
func NewCStoreSCP(aeTitle string, handler CStoreHandler) *CStoreSCP {
	return &CStoreSCP{
		aeTitle:      aeTitle,
		handler:      handler,
		allowedAETs:  make(map[string]bool),
		aetTenantMap: make(map[string]string),
		done:         make(chan struct{}),
	}
}

// SetAllowedAETitles restricts C-STORE association requests to approved AE titles.
func (s *CStoreSCP) SetAllowedAETitles(aets []string) {
	s.allowedAETs = make(map[string]bool)
	for _, aet := range aets {
		trimmed := strings.TrimSpace(aet)
		if trimmed != "" {
			s.allowedAETs[trimmed] = true
		}
	}
}

// SetTenantMap configures Calling AE Title to Tenant ID routing.
func (s *CStoreSCP) SetTenantMap(defaultTenant string, m map[string]string) {
	s.defaultTenant = defaultTenant
	s.aetTenantMap = m
}

// SetTenantHandler registers a tenant-aware C-STORE handler.
func (s *CStoreSCP) SetTenantHandler(h CStoreTenantHandler) {
	s.tenantHandler = h
}

// Start begins listening on addr (e.g. ":11112") using plain TCP.
func (s *CStoreSCP) Start(addr string) error {
	var err error
	s.listener, err = net.Listen("tcp", addr)
	if err != nil {
		return fmt.Errorf("C-STORE listen %s: %w", addr, err)
	}
	s.isTLS = false
	go s.acceptLoop()
	return nil
}

// StartTLS begins listening on addr (e.g. ":2762") with TLS encryption.
func (s *CStoreSCP) StartTLS(addr string, tlsConfig *tls.Config) error {
	var err error
	s.listener, err = tls.Listen("tcp", addr, tlsConfig)
	if err != nil {
		return fmt.Errorf("C-STORE TLS listen %s: %w", addr, err)
	}
	s.isTLS = true
	go s.acceptLoop()
	return nil
}

// IsTLS returns true if the SCP listener is operating over TLS.
func (s *CStoreSCP) IsTLS() bool {
	return s.isTLS
}

// Stop gracefully shuts down the listener and waits for active connections.
func (s *CStoreSCP) Stop() {
	close(s.done)
	if s.listener != nil {
		s.listener.Close()
	}
	s.wg.Wait()
}

func (s *CStoreSCP) acceptLoop() {
	for {
		conn, err := s.listener.Accept()
		if err != nil {
			select {
			case <-s.done:
				return
			default:
				continue
			}
		}
		s.wg.Add(1)
		go s.handleConn(conn)
	}
}

func (s *CStoreSCP) handleConn(conn net.Conn) {
	defer s.wg.Done()
	defer conn.Close()
	conn.SetDeadline(time.Now().Add(60 * time.Second))

	// Read PDU header (10 bytes: 1 type + 1 reserved + 4 length + 4 reserved)
	header := make([]byte, 10)
	if _, err := io.ReadFull(conn, header); err != nil {
		return
	}

	pduType := header[0]
	pduLen := binary.BigEndian.Uint32(header[4:8])

	switch pduType {
	case pduAssociateRQ:
		s.handleAssociateRQ(conn, pduLen)
	default:
		// Reject unsupported PDU types
		s.sendAssociateRJ(conn, RejectResultPermanent, RejectSourceProviderACSE, RejectReasonNoReasonGiven)
	}
}

func (s *CStoreSCP) handleAssociateRQ(conn net.Conn, pduLen uint32) {
	// Read the full A-ASSOCIATE-RQ PDU body
	body := make([]byte, pduLen)
	if _, err := io.ReadFull(conn, body); err != nil {
		return
	}

	if len(body) < 30 {
		s.sendAssociateRJ(conn, RejectResultPermanent, RejectSourceProviderACSE, RejectReasonNoReasonGiven)
		return
	}

	// Extract calling AE title (bytes 14-29 inclusive, 16 bytes, space-padded)
	callingAET := strings.TrimSpace(string(body[14:30]))

	// AE Title Access Control: verify calling AE Title if whitelist configured
	if len(s.allowedAETs) > 0 && !s.allowedAETs[callingAET] {
		// Reject association: Result=1 (permanent), Source=1 (user), Reason=3 (calling-AE-title-not-recognized)
		s.sendAssociateRJ(conn, RejectResultPermanent, RejectSourceUser, RejectReasonCallingAENotRecognized)
		return
	}

	// Resolve tenant ID from AE Title mapping
	tenantID := s.defaultTenant
	if mapped, ok := s.aetTenantMap[callingAET]; ok && mapped != "" {
		tenantID = mapped
	}

	// Send A-ASSOCIATE-AC
	s.sendAssociateAC(conn, callingAET)

	// Enter P-DATA-TF loop
	s.dataLoop(conn, callingAET, tenantID)
}

func (s *CStoreSCP) sendAssociateAC(conn net.Conn, callingAET string) {
	// Build minimal A-ASSOCIATE-AC PDU
	var resp bytes.Buffer
	resp.WriteByte(pduAssociateAC) // PDU type
	resp.WriteByte(0x00)           // reserved

	var body bytes.Buffer

	// Application context (UL: 1.2.840.10008.3.1.1.1)
	body.Write([]byte{
		0x10, 0x00, 0x00, 0x00,
		0x04, 0x00, 0x00, 0x00,
		0x01, 0x02, 0x00, 0x00,
	})

	// Called AE title (our AE title) — 16 bytes
	calledBytes := make([]byte, 16)
	copy(calledBytes, s.aeTitle)
	body.Write([]byte{
		0x20, 0x00, 0x00, 0x00,
		0x10, 0x00, 0x00, 0x00,
	})
	body.Write(calledBytes)

	// Calling AE title — 16 bytes
	callBytes := make([]byte, 16)
	copy(callBytes, callingAET)
	body.Write([]byte{
		0x30, 0x00, 0x00, 0x00,
		0x10, 0x00, 0x00, 0x00,
	})
	body.Write(callBytes)

	// Presentation context definitions (accept proposed contexts)
	body.Write([]byte{
		0x50, 0x00, 0x00, 0x00,
		0x04, 0x00, 0x00, 0x00,
		0x00, 0x00, 0x00, 0x00,
	})

	// User info
	body.Write([]byte{
		0x50, 0x00, 0x00, 0x00,
		0x02, 0x00, 0x00, 0x00,
		0x00, 0x00,
	})

	// Write PDU length (big-endian)
	pduLen := uint32(body.Len())
	lenBytes := make([]byte, 4)
	binary.BigEndian.PutUint32(lenBytes, pduLen)
	resp.Write(lenBytes)
	resp.Write(body.Bytes())
	conn.Write(resp.Bytes())
}

func (s *CStoreSCP) sendAssociateRJ(conn net.Conn, result, source, reason byte) {
	resp := []byte{
		pduAssociateRJ,
		0x00,                   // reserved
		0x00, 0x00, 0x00, 0x04, // PDU length = 4
		result,
		0x00,                   // reserved
		source,
		reason,                 // rejection reason code
	}
	conn.Write(resp)
}

func (s *CStoreSCP) dataLoop(conn net.Conn, callingAET, tenantID string) {
	defer conn.Close()

	// Buffer to accumulate DICOM data across P-DATA-TF PDUs
	var dicomBuf bytes.Buffer

	for {
		header := make([]byte, 10)
		if _, err := io.ReadFull(conn, header); err != nil {
			return
		}

		pduType := header[0]
		pduLen := binary.BigEndian.Uint32(header[4:8])

		switch pduType {
		case pduDataTF:
			body := make([]byte, pduLen)
			if _, err := io.ReadFull(conn, body); err != nil {
				return
			}

			if len(body) < 4 {
				continue
			}

			// PDV header: 4 bytes (length, context ID, flags)
			pdvLen := int(binary.BigEndian.Uint32(body[:2])) & 0xFFFF
			isLast := body[3]&0x02 != 0

			// PDV data follows at offset 4
			dataLen := pdvLen - 2
			if dataLen > len(body)-4 {
				dataLen = len(body) - 4
			}

			dicomBuf.Write(body[4 : 4+dataLen])

			if isLast {
				data := dicomBuf.Bytes()
				// Verify standard DICOM preamble magic bytes at offset 128
				if len(data) >= 132 && data[128] == 'D' && data[129] == 'I' && data[130] == 'C' && data[131] == 'M' {
					s.sendCStoreRSP(conn, 0x0000) // success
					if s.tenantHandler != nil {
						s.tenantHandler(data, callingAET, tenantID)
					} else if s.handler != nil {
						s.handler(data, callingAET)
					}
				} else {
					s.sendCStoreRSP(conn, 0xA700) // cannot understand
				}
				dicomBuf.Reset()
			}

		case pduReleaseRQ:
			// A-RELEASE-RP
			conn.Write([]byte{
				pduReleaseRP,
				0x00,
				0x00, 0x00, 0x00, 0x04,
				0x00, 0x00, 0x00, 0x00,
			})
			return

		default:
			if pduLen > 0 {
				io.CopyN(io.Discard, conn, int64(pduLen))
			}
			return
		}
	}
}

func (s *CStoreSCP) sendCStoreRSP(conn net.Conn, status uint16) {
	rsp := []byte{
		pduDataTF,
		0x00,
		0x00, 0x00, 0x00, 0x00,
	}
	pdv := []byte{
		0x00, 0x0E, 0x00, 0x00,
		0x01,
		0x03,
		0x00, 0x00, 0x00, 0x00,
		0x00, 0x00, 0x00, 0x0E,
		0x0E, 0x00, 0x00, 0x00,
		0x00, 0x00,
		byte(status >> 8), byte(status & 0xFF),
	}
	rsp = append(rsp, pdv...)
	pduLen := uint32(len(pdv))
	binary.BigEndian.PutUint32(rsp[4:8], pduLen)
	conn.Write(rsp)
}
