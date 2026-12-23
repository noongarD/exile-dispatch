"""Export the wiki metadata that the compact planner dataset omits."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "data" / "ggg-export"


def build():
    tree = json.loads((EXPORT / "data.json").read_text(encoding="utf-8"))
    version, revision = (EXPORT / "VERSION").read_text(encoding="utf-8").splitlines()[:2]
    details = {}
    for node_id, node in tree["nodes"].items():
        extra = {}
        if node.get("unlockConstraint"):
            extra["unlock"] = node["unlockConstraint"]
        if node.get("multipleChoiceParent"):
            extra["choice"] = node["multipleChoiceParent"]
        if node.get("grantedSkill", {}).get("typeLine"):
            extra["skill"] = node["grantedSkill"]["typeLine"]
        if node.get("flavourText"):
            extra["flavour"] = node["flavourText"]
        if node.get("recipe"):
            extra["recipe"] = node["recipe"]
        if extra:
            details[node_id] = extra
    data = {"version": version, "revision": revision, "nodes": details}
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (ROOT / "node-details-data.js").write_text(f"window.NODE_DETAILS={payload};\n", encoding="utf-8")


if __name__ == "__main__":
    build()
