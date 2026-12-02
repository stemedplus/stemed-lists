import json
import tempfile
import unittest
from pathlib import Path

from stemed_groups import build, groups

FIX = Path(__file__).parent / "fixtures" / "groups_api.json"


class TidyTest(unittest.TestCase):
    def setUp(self):
        self.listed = groups.directory(json.loads(FIX.read_text()))
        self.by = {g["slug"]: g for g in self.listed}

    def test_leaves_out_demo_test_and_hidden_groups(self):
        self.assertEqual(sorted(self.by), ["advisory-board", "chem-ed-research", "physics-teaching-circle"])

    def test_public_groups_first_then_private_by_name(self):
        self.assertEqual([g["name"] for g in self.listed],
                         ["Chemistry Education Research", "Physics Teaching Circle", "Advisory Board"])

    def test_text_is_cleaned(self):
        self.assertEqual(self.by["chem-ed-research"]["about"], "Discussion of chemistry education research.")
        self.assertIn("& more", self.by["physics-teaching-circle"]["about"])

    def test_site_avatar_and_dates(self):
        g = self.by["physics-teaching-circle"]
        self.assertEqual(g["site"], "https://physicscircle.stemedplus.org/")
        self.assertEqual(g["avatar"], "")                       # the placeholder picture is dropped
        self.assertEqual(g["created"], "2026-10-01")
        self.assertTrue(self.by["advisory-board"]["avatar"].endswith("x-bpthumb.png"))

    def test_tags_use_the_shared_lists(self):
        self.assertIn("Physics", self.by["physics-teaching-circle"]["d"])
        self.assertIn("Chemistry", self.by["chem-ed-research"]["d"])
        self.assertIn("assessment_evaluation_research", self.by["chem-ed-research"]["p"])

    def test_reads_every_page(self):
        pages = {1: [{"id": i} for i in range(100)], 2: [{"id": 100}]}
        got = groups.read_all(lambda url: pages[int(url.split("&page=")[1].split("&")[0])])
        self.assertEqual(len(got), 101)


class BuildTest(unittest.TestCase):
    def test_build_writes_page_and_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = build.build(Path(tmp), FIX)
            saved = json.loads((Path(tmp) / "groups.json").read_text())
            self.assertTrue((Path(tmp) / "index.html").exists())
        self.assertTrue(saved["status"]["ok"])
        self.assertEqual(len(saved["groups"]), 3)
        self.assertEqual(len(saved["disciplines"]), 17)
        self.assertEqual(data["groups"], saved["groups"])

    def test_a_failed_read_keeps_the_last_list(self):
        old = [{"id": 1, "name": "Kept"}]
        orig = groups.read_all
        groups.read_all = lambda get=None: (_ for _ in ()).throw(OSError("down"))
        try:
            got, status = build.gather(previous=lambda: old)
        finally:
            groups.read_all = orig
        self.assertEqual(got, old)
        self.assertFalse(status["ok"])
        self.assertEqual(status["kept"], 1)


if __name__ == "__main__":
    unittest.main()
