"""Offline regression tests. Pass --repo PATH to check local Git objects as well."""
import argparse
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gip
import gitdata
from reindex import terms

MAIN = "1c0bd4bbccb377efafc76d8a3f982794c067aa00"
PR42 = "f359c90b6207d28a7294561b8bc226aa10e7ffe3"
REPO = None


def query(*args):
    prefix = ["--repo", str(REPO)] if REPO is not None else []
    return gip.run(gip.parser().parse_args(prefix + list(args)))


class IndexTests(unittest.TestCase):
    def test_snapshot(self):
        s = query("stats")
        self.assertEqual(s["main"], MAIN)
        self.assertEqual((s["branches"], s["commits"], s["versions"]), (42, 188, 5005))
        self.assertEqual((s["files"], s["unique_blobs"], s["extra_paths"]), (1971, 1969, 205))
        self.assertEqual((s["records"], s["links"], s["unreferenced_rows"]), (418, 965, 91))
        self.assertEqual((s["pr_records"], s["desk"], len(s["families"])), (288, 26, 11))
        self.assertEqual(query("files", "--pr", "42")["total"], 1973)
        self.assertEqual(query("history", "ledger/records.jsonl")["total"], 47)
        self.assertEqual(query("aliases", "brauer-manin")["total"], 1)
        paths = {r["path"] for r in gitdata.read_index("files")}
        self.assertTrue(all(p in paths for r in gitdata.read_index("records") for p in r["refs"]))

    def test_search(self):
        self.assertEqual(terms({"idea": "Λ"}), ["Λ"])
        self.assertEqual(terms({"reason": "λ"}), ["λ"])
        for symbol, n in zip("Λλμζχ", (26, 58, 29, 23, 20)):
            self.assertEqual(query("search", symbol)["total"], n)
        self.assertEqual(query("search", "MÖBIUS"), query("search", "Mo\u0308bius"))
        self.assertEqual(query("search", "反射", "双线性")["total"], 7)
        self.assertIn("Λ", gip.excerpt("长行" * 500 + "Λ", ["Λ"]))
        self.assertIsNone(gip.excerpt("λ", ["Λ"]))

    def test_revision_and_pr_collision(self):
        main = query("show", "SV-109")
        old = query("show", "sv-109", "--pr", "21")
        self.assertNotEqual(main["fingerprint"], old["fingerprint"])
        self.assertIn(MAIN, main["source"])
        self.assertIn(query("pr", "21")["head"], old["source"])
        self.assertFalse(query("pr", "2")["ledger_delta_indexed"])
        self.assertEqual(query("pr", "1")["kind"], "issue")
        self.assertEqual(query("pr", "42")["snapshot_diff_against_main"]["total"], 5)
        self.assertEqual(query("files", "--rev", PR42[:7])["commit"], PR42)
        with self.assertRaisesRegex(ValueError, "PR delta"):
            query("show", "AC-03", "--pr", "42")

    def test_unverified_sources(self):
        d = query("desk", "L-goldbach-binary-pointwise-positivity")
        self.assertEqual(d["items"][0]["status"], "closed")
        self.assertIn("不代表二公验真", d["warning"])
        self.assertIn("citation_gap", query("show", "AC-03"))
        self.assertIn(PR42, query("show", "SV-122")["challenge_source"])

    def test_reject_invalid_inputs(self):
        for args in [("pr", "99"), ("files", "--rev", "HEAD"), ("files", "--rev", "0000000"),
                     ("files", "--pr", "21", "--rev", MAIN), ("search", "--limit", "-1"),
                     ("read", "../pins.json"), ("read", "README.md", "--lines", "-1")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                query(*args)


class LocalGitTests(unittest.TestCase):
    def setUp(self):
        if REPO is None:
            self.skipTest("use --repo PATH for Git object checks")

    def test_blob_and_text(self):
        record = query("show", "SV-109", "--pr", "21", "--full")
        self.assertEqual(record["fingerprint"], query("show", "SV-109", "--pr", "21")["fingerprint"])
        self.assertEqual(query("show", "AC-03", "--pr", "42", "--full")["upstream_record"]["id"], "AC-03")
        self.assertEqual(query("search", "SV-122", "--rev", PR42[:7])["commit"], PR42)
        first = query("read", "ledger/records.jsonl", "--lines", "1")
        self.assertEqual(len(first["text"].splitlines()), 1)
        for symbol, n in (("Λ", 26), ("λ", 58)):
            hits = query("grep", symbol, "--prefix", "ledger/records.jsonl", "--limit", "0")
            self.assertEqual(hits["total"], n)
            self.assertTrue(all(symbol in row["text"] for row in hits["items"]))

    def test_full_rebuild(self):
        r = query("verify", "--all")
        self.assertTrue(r["all_indexes_rebuilt"])
        self.assertEqual((r["checked_branch_heads"], r["verified_blobs"]), (42, 4869))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--repo", type=Path)
    options, remaining = parser.parse_known_args()
    REPO = options.repo
    unittest.main(argv=[sys.argv[0], *remaining])
