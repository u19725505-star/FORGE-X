import json
from pathlib import Path
from forge_x.artifacts import build_manifest


def test_manifest_records_hash_and_size(tmp_path):
    (tmp_path / "result.txt").write_text("hello", encoding="utf-8")
    output = tmp_path / "artifacts" / "manifest.json"
    manifest = build_manifest(tmp_path, output)
    assert manifest["files"][0]["path"] == "result.txt"
    assert manifest["files"][0]["size_bytes"] == 5
    assert json.loads(output.read_text(encoding="utf-8"))["schema_version"] == "1.0"
