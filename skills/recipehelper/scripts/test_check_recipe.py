import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_recipe as cr  # noqa: E402

GOOD = (HERE.parent / "references" / "example.md").read_text(encoding="utf-8")


class Check(unittest.TestCase):
    def test_example_passes(self):
        self.assertEqual(cr.check(GOOD), [])

    def test_order(self):
        bad = GOOD.replace("## Ingredients", "## TEMP").replace("## Instructions", "## Ingredients")
        self.assertIn("sections are out of order or repeated", cr.check(bad.replace("## TEMP", "## Instructions")))

    def test_credit_required_and_complete(self):
        self.assertIn("Credit section is missing", cr.check(GOOD.split("## Credit")[0]))
        bad = GOOD.replace("- Creator: Robin Placeholder (@robin.example)", "- Creator:")
        self.assertIn("Credit is missing: Creator", cr.check(bad))

    def test_empty_section_and_uncredited_image(self):
        self.assertIn("empty section: Notes", cr.check(GOOD.replace("## Credit", "## Notes\n\n## Credit")))
        bad = GOOD.replace("Photo: Robin", "By Robin")
        self.assertTrue(any(p.startswith("image needs") for p in cr.check(bad)))


if __name__ == "__main__":
    unittest.main()
