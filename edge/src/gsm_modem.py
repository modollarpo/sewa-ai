"""
SEWA XAI — Offline Hardware GSM AT-Modem SMS Dispatcher.

Provides deterministic AT-command SMS alerting over a local USB/UART GSM modem
(e.g., SIM800L, SIM7600, Quectel EC25) for low-connectivity edge clinics.
Never fabricates or mocks delivery when hardware is absent.
"""

from __future__ import annotations

import logging
import os
import re
import time
from typing import Optional

logger = logging.getLogger("sewa-edge.gsm")

_E164_RE = re.compile(r"^\+[1-9]\d{6,14}$")


class GsmModemError(RuntimeError):
    """Raised when the GSM modem fails to initialize or transmit an SMS."""


class GsmModemSmsClient:
    """Sends plain-text SMS alerts via standard 3GPP AT commands over serial."""

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout_secs: float = 5.0,
    ) -> None:
        self.port = (port if port is not None else os.getenv("GSM_SERIAL_PORT", "")).strip()
        self.baudrate = int(os.getenv("GSM_BAUDRATE", str(baudrate)))
        self.timeout_secs = timeout_secs

    @property
    def is_configured(self) -> bool:
        """Return True when a serial device path is configured."""
        return bool(self.port)

    @staticmethod
    def validate_phone(recipient: str) -> str:
        """Validate E.164 phone number format."""
        cleaned = recipient.strip()
        if not _E164_RE.match(cleaned):
            raise ValueError(f"Invalid E.164 recipient phone number: {recipient!r}")
        return cleaned

    def send_sms(self, recipient: str, message: str) -> dict[str, str]:
        """Transmit an SMS via AT+CMGF=1 / AT+CMGS. Raises GsmModemError on failure."""
        if not self.is_configured:
            raise GsmModemError("GSM_SERIAL_PORT is not configured")

        phone = self.validate_phone(recipient)
        sanitized_msg = message.replace("\x1a", " ").replace("\r", " ").strip()[:160]
        if not sanitized_msg:
            raise ValueError("SMS message body cannot be empty")

        try:
            import serial  # type: ignore[import-untyped]
        except ImportError as exc:
            raise GsmModemError("pyserial is not installed in this environment") from exc

        try:
            with serial.Serial(self.port, self.baudrate, timeout=self.timeout_secs) as ser:
                self._send_at(ser, "AT", expected="OK")
                self._send_at(ser, "AT+CMGF=1", expected="OK")
                ser.write(f'AT+CMGS="{phone}"\r'.encode("ascii"))
                time.sleep(0.3)
                prompt = ser.read(ser.in_waiting or 64).decode("ascii", errors="ignore")
                if ">" not in prompt:
                    raise GsmModemError(f"Modem did not return '>' prompt: {prompt!r}")

                ser.write(sanitized_msg.encode("ascii", errors="replace") + b"\x1a")
                time.sleep(1.5)
                resp = ser.read(ser.in_waiting or 256).decode("ascii", errors="ignore")
                if "OK" not in resp and "+CMGS:" not in resp:
                    raise GsmModemError(f"SMS transmission unconfirmed: {resp!r}")

                logger.info("Offline GSM SMS sent", extra={"recipient": phone, "port": self.port})
                return {"status": "sent", "recipient": phone, "port": self.port}
        except GsmModemError:
            raise
        except Exception as exc:
            raise GsmModemError(f"Serial GSM error on {self.port}: {exc}") from exc

    @staticmethod
    def _send_at(ser: object, cmd: str, expected: str = "OK") -> str:
        """Write an AT command and verify the expected response token."""
        ser.write(f"{cmd}\r".encode("ascii"))  # type: ignore[attr-defined]
        time.sleep(0.25)
        raw = ser.read(ser.in_waiting or 128).decode("ascii", errors="ignore")  # type: ignore[attr-defined]
        if expected not in raw:
            raise GsmModemError(f"AT command {cmd!r} failed: {raw!r}")
        return raw
