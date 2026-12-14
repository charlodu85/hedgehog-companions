import json
from pathlib import Path
import struct
import tempfile
import unittest

from scripts import check_catalog


class CatalogTests(unittest.TestCase):
    def test_metadata(self):
        self.assertEqual(check_catalog.validate(check_catalog.ROOT, assets=False), [])

    def sample(self, root, entries):
        catalog = {"version": 1, "sprite_version": 2, "companions": entries}
        rules = {"minimum_score": 4, "minimum_margin": 2, "rules": {}}
        (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        (root / "topic_rules.json").write_text(json.dumps(rules), encoding="utf-8")

    def test_rejects_bad_path_and_duplicate_slug(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            entry = {"slug": "nature", "name": "Nature", "description": "Plants",
                     "spritesheet": "../../sprites.png"}
            self.sample(root, [entry, entry.copy()])
            errors = check_catalog.validate(root)
        self.assertTrue(any("invalid spritesheet path" in e for e in errors))
        self.assertTrue(any("duplicate slug" in e for e in errors))

    def test_rejects_legacy_dimensions_under_v2_catalog(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sprite = root / "companions" / "nature" / "spritesheet.png"
            sprite.parent.mkdir(parents=True)
            sprite.write_bytes(check_catalog.PNG_PREFIX + struct.pack(">IIBBBBB", 1536, 1872, 8, 6, 0, 0, 0))
            self.sample(root, [{"slug": "nature", "name": "Nature", "description": "Plants",
                                "spritesheet": "companions/nature/spritesheet.png"}])
            errors = check_catalog.validate(root)
        self.assertTrue(any("incorrect PNG dimensions" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
