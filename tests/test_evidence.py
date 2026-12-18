import pytest
from forge_x.evidence import EvidenceRecord, sha256_bytes


def test_evidence_status_and_hash():
    record = EvidenceRecord("E-001", "Drawing dimension", "drawing.pdf:p2", "verified")
    assert record.status == "verified"
    assert sha256_bytes(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_invalid_status_rejected():
    with pytest.raises(ValueError):
        EvidenceRecord("E-002", "Claim", "unknown", "passed")
