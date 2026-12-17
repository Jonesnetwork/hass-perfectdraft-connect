"""Check release identity and source syntax."""
import ast
import json
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
component = root / "custom_components" / "perfectdraft"
manifest = json.loads((component / "manifest.json").read_text())
hacs = json.loads((root / "hacs.json").read_text())
assert manifest["domain"] == "perfectdraft"
assert manifest["name"] == hacs["name"] == "Perfect Draft Connect"
ref = os.environ.get("GITHUB_REF", "")
if ref.startswith("refs/tags/"):
    assert ref == "refs/tags/v" + manifest["version"], "Tag/manifest mismatch"
for path in component.rglob("*.py"):
    ast.parse(path.read_text(), filename=str(path))
for path in component.rglob("*.json"):
    json.loads(path.read_text())
print("Release identity and source syntax validated")
