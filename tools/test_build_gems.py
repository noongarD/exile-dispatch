"""Tests for build_gems.py (small fixture in the Path of Building data layout)."""

from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

import build_gems


def gem(name: str, effect: str, tier: int, *, support: bool = False, tags: tuple[str, ...] = ()) -> str:
    all_tags = tags + (("support",) if support else ())
    body = "".join(f"\t\t\t{t} = true,\n" for t in all_tags)
    return (
        f'\t["Metadata/{effect}"] = {{\n\t\tname = "{name}",\n\t\tgrantedEffectId = "{effect}",\n'
        f"\t\ttags = {{\n{body}\t\t}},\n\t\tgemType = \"{'Support' if support else 'Spell'}\",\n"
        f"\t\treqStr = 0,\n\t\treqDex = 0,\n\t\treqInt = 100,\n\t\tTier = {tier},\n\t}},\n"
    )


def skill(effect: str, description: str, levels: str) -> str:
    return (
        f'skills["{effect}"] = {{\n\tname = "x",\n\tdescription = "{description}",\n'
        f"\tlevels = {{\n{levels}\t}},\n}}\n"
    )


def level(index: int, requirement: int, spirit: int = 0) -> str:
    cost = f"spiritReservationFlat = {spirit}, " if spirit else ""
    return f"\t\t[{index}] = {{ {cost}levelRequirement = {requirement}, }},\n"


class BuildGemsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = pathlib.Path(self.tmp.name)
        self.data = root / "Data"
        (self.data / "Skills").mkdir(parents=True)
        (self.data / "Gems.lua").write_text(
            "return {\n"
            + gem("Ice Nova", "Nova", 3, tags=("area",))
            + gem("Skeleton", "Skel", 1, tags=("persistent",))
            + gem("Added Cold", "Cold", 2, support=True)
            + gem("Granted Only", "Item", 0)
            + gem("Spectre: {0}", "Spec", 5)
            + "}\n",
            encoding="utf-8",
        )
        (self.data / "Skills" / "act_int.lua").write_text(
            skill("Nova", "Conjure a [Nova|wave] of [Ice].", level(1, 0) + level(2, 3) + level(3, 6))
            + skill("Skel", "Summon skeletons.", level(1, 0, 15) + level(2, 3, 15))
            + skill("Cold", "Supports [Attack|Attacks].", level(1, 0))
            + skill("Item", "From an item.", level(1, 0))
            + skill("Spec", "Template.", level(1, 0)),
            encoding="utf-8",
        )
        self.polish = root / "pl.tsv"
        self.polish.write_text(
            "Ice Nova\tFala lodu wokół ciebie.\nSkeleton\tPrzywołuje szkielety.\nAdded Cold\tDodaje zimno.\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_keeps_only_cuttable_gems_with_level_and_clean_text(self) -> None:
        gems = build_gems.collect(self.data, self.polish)
        by_name = {g["n"]: g for g in gems}
        self.assertEqual(sorted(by_name), ["Added Cold", "Ice Nova", "Skeleton"])
        self.assertEqual(by_name["Ice Nova"]["k"], "a")
        self.assertEqual(by_name["Ice Nova"]["t"], 3)
        self.assertEqual(by_name["Ice Nova"]["l"], 6)
        self.assertEqual(by_name["Ice Nova"]["c"], "i")
        self.assertEqual(by_name["Ice Nova"]["d"], "Conjure a wave of Ice.")
        self.assertEqual(by_name["Ice Nova"]["p"], "Fala lodu wokół ciebie.")
        self.assertEqual(by_name["Skeleton"]["l"], 1)
        self.assertEqual(by_name["Skeleton"]["s"], 15)
        self.assertEqual(by_name["Added Cold"]["k"], "s")
        self.assertNotIn("l", by_name["Added Cold"])

    def test_missing_translation_stops_the_build(self) -> None:
        self.polish.write_text("Ice Nova\tFala lodu.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Skeleton"):
            build_gems.collect(self.data, self.polish)

    def test_written_file_is_readable_by_the_page(self) -> None:
        out = pathlib.Path(self.tmp.name) / "gems-data.js"
        build_gems.write(out, build_gems.collect(self.data, self.polish), "2026-12-22")
        text = out.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("window.GEMS="))
        data = json.loads(text.removeprefix("window.GEMS=").rstrip().removesuffix(";"))
        self.assertEqual(data["date"], "2026-12-22")
        self.assertEqual(len(data["gems"]), 3)


if __name__ == "__main__":
    unittest.main()
