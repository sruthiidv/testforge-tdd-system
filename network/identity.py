"""Cryptographic identity and digital signatures for AI agents."""

import hashlib
import hmac
import json
import secrets
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Optional


@dataclass
class SignedEnvelope:
    """Tamper-evident cryptographically signed message envelope."""
    sender_id: str
    recipient_id: str
    action: str
    payload: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)
    nonce: str = field(default_factory=lambda: secrets.token_hex(8))
    signature: str = ""

    def get_canonical_bytes(self) -> bytes:
        """Serialize envelope payload without signature for hashing/signing."""
        data = {
            "sender_id": self.sender_id,
            "recipient_id": self.recipient_id,
            "action": self.action,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
        }
        return json.dumps(data, sort_keys=True).encode("utf-8")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class AgentIdentity:
    """Cryptographic keypair and signing mechanism for an autonomous agent."""

    def __init__(self, agent_id: str, secret_key: Optional[str] = None):
        self.agent_id = agent_id
        # In a production system this could be Ed25519/RSA; we use HMAC-SHA256 with 256-bit cryptosecure secret
        self._private_key = secret_key or secrets.token_hex(32)
        # Public key is a deterministic cryptographic hash of identity and public material
        self.public_key = hashlib.sha256(f"{self.agent_id}:{self._private_key}".encode("utf-8")).hexdigest()

    def sign_envelope(self, recipient_id: str, action: str, payload: Dict[str, Any]) -> SignedEnvelope:
        """Create and sign a message envelope."""
        envelope = SignedEnvelope(
            sender_id=self.agent_id,
            recipient_id=recipient_id,
            action=action,
            payload=payload,
            timestamp=time.time(),
            nonce=secrets.token_hex(8),
        )
        canonical = envelope.get_canonical_bytes()
        signature = hmac.new(
            self._private_key.encode("utf-8"),
            canonical,
            hashlib.sha256,
        ).hexdigest()
        envelope.signature = signature
        return envelope

    def verify_signature(self, envelope: SignedEnvelope) -> bool:
        """Verify if the envelope was genuinely signed with this identity's key."""
        if envelope.sender_id != self.agent_id:
            return False
        expected = hmac.new(
            self._private_key.encode("utf-8"),
            envelope.get_canonical_bytes(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, envelope.signature)


def verify_envelope(envelope: SignedEnvelope, identity: AgentIdentity) -> bool:
    """Standalone signature verification."""
    return identity.verify_signature(envelope)
