from dataclasses import dataclass
import hashlib
import json
from typing import Any


@dataclass(frozen=True)
class DnsLedgerEntry:
    seq: int
    prev_hash: str
    operation: str
    resolver_id: str
    payload_json: str
    entry_hash: str


def compute_dns_hash(seq: int, prev_hash: str, operation: str, resolver_id: str, payload_json: str) -> str:
    canonical = f"{seq}|{prev_hash}|{operation}|{resolver_id}|{payload_json}".encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


class HybridDnsAuditLedger:
    """Tamper-evident SHA-256 hash chain attesting every hybrid DNS / AD resolver evaluation."""

    def __init__(self) -> None:
        self._entries: list[DnsLedgerEntry] = []

    def append(self, operation: str, resolver_id: str, payload: dict[str, Any]) -> DnsLedgerEntry:
        seq = len(self._entries) + 1
        prev_hash = self._entries[-1].entry_hash if self._entries else "0" * 64
        payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        entry_hash = compute_dns_hash(seq, prev_hash, operation, resolver_id, payload_json)
        entry = DnsLedgerEntry(
            seq=seq,
            prev_hash=prev_hash,
            operation=operation,
            resolver_id=resolver_id,
            payload_json=payload_json,
            entry_hash=entry_hash,
        )
        self._entries.append(entry)
        return entry

    def verify(self) -> tuple[bool, str]:
        prev = "0" * 64
        for idx, entry in enumerate(self._entries, start=1):
            if entry.seq != idx:
                return False, f"sequence mismatch at position {idx}: got {entry.seq}"
            if entry.prev_hash != prev:
                return False, f"broken previous hash link at seq {entry.seq}"
            expected = compute_dns_hash(
                entry.seq,
                entry.prev_hash,
                entry.operation,
                entry.resolver_id,
                entry.payload_json,
            )
            if expected != entry.entry_hash:
                return False, f"sha256 digest mismatch at seq {entry.seq} ({entry.resolver_id})"
            prev = entry.entry_hash
        return True, "ok"

    def head_hash(self) -> str:
        return self._entries[-1].entry_hash if self._entries else "0" * 64

    def entries(self) -> list[DnsLedgerEntry]:
        return list(self._entries)

    def to_report(self) -> dict[str, Any]:
        ok, msg = self.verify()
        return {
            "entry_count": len(self._entries),
            "chain_valid": ok,
            "status_message": msg,
            "head_hash": self.head_hash(),
            "entries": [
                {
                    "seq": e.seq,
                    "operation": e.operation,
                    "resolver_id": e.resolver_id,
                    "prev_hash": e.prev_hash,
                    "entry_hash": e.entry_hash,
                }
                for e in self._entries
            ],
        }
