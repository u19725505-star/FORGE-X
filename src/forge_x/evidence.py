from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any
import hashlib
import json


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    description: str
    source: str
    status: str
    sha256: str | None = None

    def __post_init__(self) -> None:
        if not self.evidence_id.strip():
            raise ValueError("evidence_id cannot be empty")
        if self.status not in {"verified", "unverified", "uncertain", "rejected"}:
            raise ValueError("Unsupported evidence status")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_evidence_json(records: list[EvidenceRecord], path: str) -> None:
    payload: dict[str, Any] = {
        "schema_version": "1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "records": [asdict(record) for record in records],
    }
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
