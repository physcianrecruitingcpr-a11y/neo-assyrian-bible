"""Run with:  python3 -I tools/tests/test_build.py"""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from build_bible import build  # noqa: E402


class BuildTest(unittest.TestCase):
    def test_pairs_verses_by_reference(self):
        data, report = build(os.path.join(HERE, "fixtures/ara"), os.path.join(HERE, "fixtures/eng"))
        john = data["books"][0]
        self.assertEqual(john["id"], "JHN")
        self.assertEqual(john["testament"], "NT")
        self.assertTrue(john["hasAramaic"])
        self.assertEqual(john["nameRoman"], "yokhanan")
        v1, v2, v3 = john["chapters"][0]["verses"]
        self.assertEqual(v1["english"], "Peace, God.")
        self.assertEqual(v1["aramaic"], "ܫܠܵܡܵܐ ܐܲܠܵܗܵܐ܀")
        self.assertEqual(v1["pronunciationSimple"], "shlama alaha.")
        self.assertEqual(v2["aramaic"], "ܒܹܝܬ݂ܵܐ ܡܠܬܐ")      # footnote removed
        self.assertEqual(v2["unpointedWords"], 1)
        self.assertNotIn("aramaic", v3)
        self.assertEqual(report, ["JHN 1:3 missing in Aramaic"])


if __name__ == "__main__":
    unittest.main()
