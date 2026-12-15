"""The validator must catch invented quotes and wrong shapes, not just pass good examples."""
import copy
import json
import shutil
from pathlib import Path

import validate

HERE = Path(__file__).parent


def test_all_examples_pass():
    for folder in sorted(p for p in HERE.iterdir() if (p / "output.json").exists()):
        assert validate.check(folder) == [], folder.name


def _tamper(tmp_path: Path, mutate) -> list[str]:
    folder = tmp_path / "customer-intent"
    shutil.copytree(HERE / "customer-intent", folder)
    data = json.loads((folder / "output.json").read_text(encoding="utf-8"))
    mutate(data)
    (folder / "output.json").write_text(json.dumps(data), encoding="utf-8")
    return validate.check(folder)


def test_invented_quote_is_caught(tmp_path):
    def m(d):
        d["reviews"][0]["likes"][0]["evidence"] = "The zipper pockets are amazing"
    assert any("evidence not found" in p for p in _tamper(tmp_path, m))


def test_bad_enum_is_caught(tmp_path):
    def m(d):
        d["reviews"][1]["purchase_intent"] = "very high"
    assert any("schema" in p for p in _tamper(tmp_path, m))


def test_missing_field_is_caught(tmp_path):
    def m(d):
        del d["reviews"][2]["blockers"]
    assert any("schema" in p for p in _tamper(tmp_path, m))
