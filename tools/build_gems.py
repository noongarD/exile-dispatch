"""Buduje gems-data.js z danych Path of Building Community (PoE2) i polskich opisów.

Użycie: python -I tools/build_gems.py <PathOfBuilding-PoE2>/src/Data . --date 2026-12-22
Pliki źródłowe są tylko czytane jako tekst, nic z nich nie jest uruchamiane.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re

QUOTED = r'"((?:[^"\\]|\\.)*)"'


def clean(text: str) -> str:
    text = text.replace("\\n", " ").replace('\\"', '"')
    text = re.sub(r"\[([^\]|]+)\|([^\]]+)\]", r"\2", text)
    text = re.sub(r"\[([^\]]+)\]", r"\1", text)
    return " ".join(text.split())


def field(block: str, name: str) -> str:
    match = re.search(rf"(?m)^\t\t{name} = {QUOTED}", block)
    return match.group(1) if match else ""


def number(block: str, name: str) -> int:
    match = re.search(rf"(?m)^\t\t{name} = (\d+)", block)
    return int(match.group(1)) if match else 0


def read_skills(data: pathlib.Path) -> dict[str, str]:
    blocks: dict[str, str] = {}
    for path in sorted((data / "Skills").glob("*.lua")):
        for block in re.split(r'(?m)^skills\["', path.read_text(encoding="utf-8"))[1:]:
            blocks[block.split('"')[0]] = block
    return blocks


def description(block: str) -> str:
    match = re.search(rf"(?m)^\tdescription = {QUOTED}", block)
    return clean(match.group(1)) if match else ""


def level_row(block: str, level: int) -> str:
    match = re.search(rf"(?m)^\t\t\[{level}\] = \{{(.*)$", block)
    return match.group(1) if match else ""


def value(row: str, name: str) -> int | None:
    match = re.search(rf"\b{name} = (\d+)", row)
    return int(match.group(1)) if match else None


def read_polish(path: pathlib.Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return dict(line.split("\t", 1) for line in lines if line.strip() and not line.startswith("#"))


def collect(data: pathlib.Path, polish: pathlib.Path) -> list[dict]:
    """Gemy, które gracz wycina z Uncut Skill/Support Gem (mają Tier)."""
    skills = read_skills(data)
    translations = read_polish(polish)
    gems: dict[tuple[str, str], dict] = {}
    for block in re.split(r'(?m)^\t\["', (data / "Gems.lua").read_text(encoding="utf-8"))[1:]:
        name, tier = field(block, "name"), number(block, "Tier")
        if not tier or "{" in name or "DNT" in name:
            continue
        tag_table = re.search(r"tags = \{(.*?)\n\t\t\}", block, re.S)
        tags = re.findall(r"(\w+) = true", tag_table.group(1)) if tag_table else []
        kind = "s" if "support" in tags or field(block, "gemType") == "Support" else "a"
        skill = skills.get(field(block, "grantedEffectId"), "")
        requirements = {key: number(block, f"req{key.title()}") for key in ("str", "dex", "int")}
        entry = {
            "n": name,
            "k": kind,
            "t": tier,
            "c": "".join(key[0] for key, amount in requirements.items() if amount),
            "g": sorted(tags),
            "d": description(skill),
        }
        if kind == "a":
            required = value(level_row(skill, tier), "levelRequirement")
            if required is None:
                raise ValueError(f"Brak wymaganego poziomu: {name}")
            entry["l"] = max(required, 1)
            if weapon := field(block, "weaponRequirements"):
                entry["w"] = weapon
            if spirit := value(level_row(skill, 1), "spiritReservationFlat"):
                entry["s"] = spirit
        if (name, kind) in gems:
            raise ValueError(f"Dwa gemy o tej samej nazwie: {name}")
        gems[name, kind] = entry

    missing = sorted(name for name, _ in gems if name not in translations)
    if missing:
        raise ValueError(f"Brak polskiego opisu ({len(missing)}): {', '.join(missing)}")
    for (name, _), entry in gems.items():
        entry["p"] = translations[name]
    return sorted(gems.values(), key=lambda g: (g["n"], g["k"]))


def write(path: pathlib.Path, gems: list[dict], date: str) -> None:
    payload = json.dumps({"date": date, "gems": gems}, ensure_ascii=False, separators=(",", ":"))
    path.write_text(f"window.GEMS={payload};\n", encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=pathlib.Path, help="folder src/Data z Path of Building (PoE2)")
    parser.add_argument("root", type=pathlib.Path, help="folder strony")
    parser.add_argument("--date", required=True, help="data danych źródłowych, RRRR-MM-DD")
    args = parser.parse_args()
    gems = collect(args.data, args.root / "tools" / "gems_pl.tsv")
    write(args.root / "gems-data.js", gems, args.date)
    print("gemy:", len(gems), "umiejętności:", sum(g["k"] == "a" for g in gems))


if __name__ == "__main__":
    main()
