"""对本地 Wave64 固定数据的可重复测试。所有损坏和缺失均在内存模拟。"""
import argparse
import contextlib
import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.dont_write_bytecode = True
SPEC = importlib.util.spec_from_file_location("wave64", Path(__file__).with_name("wave64.py"))
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)
ROOT = app.default_root()


class WaveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = app.Library(ROOT)

    def run_query(self, *args):
        return app.query(self.lib, app.parse(args))

    def test_stats(self):
        result = self.run_query("stats")
        self.assertEqual((result["sources"], result["records"], result["manuscripts"]),
                         (18298, 4695, 371))
        self.assertEqual(dict(result["availability"]),
                         {"core": 43, "archive": 320, "附件未收录": 8, "目录": 17927})
        self.assertEqual(result["facts"]["solved"], 0)
        self.assertEqual(result["facts"]["goals"], 7)

    def test_read_commands(self):
        rows = self.run_query("read", "w07376~11-22")
        self.assertEqual(rows, self.run_query("show", "W07376", "--lines", "11:22"))
        exact = (ROOT / "core/W07376.txt").read_text(encoding="utf8").splitlines()
        self.assertEqual(rows["text"], list(enumerate(exact[10:22], 11)))
        self.assertIn(["K494", "11-43"], rows["overlapping_numeric_pointers"])
        self.assertIn("X381", rows["alerts"])
        self.assertNotIn("K494", rows["alerts"])
        self.assertEqual(len(self.run_query("read", "W04455")["text"]), 105)
        self.assertEqual(self.run_query("read", "W04455:105")["text"][0][0], 105)
        self.assertEqual(self.run_query("read", "W06582:86")["local"], "archive")

    def test_all_numbered_texts(self):
        count = 0
        for w, m in self.lib.mss.items():
            if m["path"]:
                rows = self.lib.show(w, full=True)
                self.assertEqual(len(rows["text"]), m["lines"])
                count += 1
        self.assertEqual(count, 363)

    def test_records_and_errata(self):
        record = self.run_query("status", "o234")
        self.assertIn("09-rank.md", record["note"])
        self.assertTrue({"review", "pending"} <= set(record["menus"]))
        self.assertIn("O234", self.lib.show("W06582")["alerts"])
        self.assertEqual(self.lib.show("k015")["status"], "收窄")
        self.assertIn("withdraw", self.lib.show("efg.028")["menus"])
        self.assertIn("pending", self.lib.show("K365")["menus"])
        self.assertIn("X381", [r["id"] for r in self.lib.show("K494")["linked_alerts"]])
        self.assertIn("X380", [r["id"] for r in self.lib.show("K494")["comparisons"]])
        self.assertEqual(self.lib.show("fc-P02")["id"], "FC-p02")

    def test_725(self):
        rows = self.run_query("725")
        mapping = {row["id"]: [r["id"] for r in row["records"]] for row in rows}
        self.assertEqual(mapping, {"S90": ["K493", "U003", "Q04"],
                                   "S94": ["F09", "F13"], "S96": ["R02", "U000"],
                                   "S99": ["O340", "U017"], "S104": ["K494"]})
        row = self.run_query("725", "104")[0]
        self.assertEqual(row["citations"], ["W07376~11-22", "W07376~33-42"])
        self.assertIn(app.KB, row["url"])
        self.assertEqual(row, self.run_query("725", "s104")[0])
        self.assertEqual(len(row["records"][0]["pointers"]), 2)

    def test_pagination(self):
        page = self.run_query("index", "review", "--offset", "1", "--limit", "2")
        self.assertEqual(page["total"], 97)
        self.assertEqual([v["id"] for v in page["items"]], ["K065", "K100"])
        for name, total in (("pending", 23), ("selected", 95), ("withdraw", 35),
                            ("goals", 7), ("failed", 14), ("open", 11),
                            ("original", 13), ("archive", 320), ("core", 43)):
            self.assertEqual(self.run_query("index", name)["total"], total)

    def test_search_operators_and_math_case(self):
        result = self.run_query("search", "09-rank.md", "--scope", "records",
                                "--menu", "pending")
        self.assertIn("O234", [x["id"] for x in result["items"]])
        self.assertNotEqual(app.normalize("Λ"), app.normalize("λ"))
        self.assertEqual(app.normalize("GRH"), "grh")
        result = self.run_query("search", "Liouville", "乘法", "--scope", "core", "--limit", "300")
        self.assertIn(("W04455", 12), [(x["id"], x["line"]) for x in result["items"]])
        self.assertGreater(self.run_query("search", "S104", "--scope", "notes")["total"], 0)
        self.assertEqual(self.run_query("search", "Qtest.NOTHERE.[+].*", "--limit", "3")["total"], 0)

    def test_real_verification(self):
        v = self.run_query("verify")
        self.assertEqual((v["root_sums"], v["manifest_rows"], v["data_files"],
                          v["original_files"]), (395, 394, 393, 13))
        self.assertTrue(v["pdf_verified"])
        self.assertEqual(len(v["external_zip_not_checked"]), 2)

    def test_read_only_execution(self):
        # 仅调用查询函数。不触发解释器、网络或数据中的任何命令。
        real_open = Path.open

        def open_for_read(path, mode="r", *args, **kwargs):
            self.assertIn(mode, ("r", "rb"))
            return real_open(path, mode, *args, **kwargs)

        with patch.object(Path, "open", open_for_read):
            self.lib.verify()
            self.lib.show("W04455~1-5")
            self.lib.tasks()
            self.run_query("search", "S104", "--scope", "notes")

    def test_missing_or_unavailable_texts(self):
        for w in ("W00001", "W05312", "W05729"):
            self.assertIn(self.lib.show(w)["local"], ("目录", "附件未收录"))
            with self.assertRaisesRegex(ValueError, "未收录正文"):
                self.run_query("read", w)
        with self.assertRaises(ValueError):
            self.run_query("show", "W99999")
        with self.assertRaises(ValueError):
            self.run_query("725", "S105")

    def test_bad_inputs(self):
        for span in ("0", "-1", "1-", "100-20", "106", "10-106", "", "x", "1-2-3"):
            with self.subTest(span=span), self.assertRaises(ValueError):
                self.lib.show("W04455", span)
        for argv in (("read", "K015"), ("show", "../W04455"), ("read", "W04455~1", "--lines", "2"),
                     ("index", "open", "--offset", "-1"), ("index", "--limit", "0"),
                     ("search", "  "), ("search", "x", "--scope", "notes", "--menu", "review")):
            with self.subTest(argv=argv), self.assertRaises(ValueError):
                self.run_query(*argv)

    def test_bad_paths_and_aliases(self):
        for name in ("../original/a", "original/.//a", "/index/a", "core/../a",
                     "original/NUL.txt", "C:/test", "core/a:stream", "index\\x", "//server/share"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                app.safe_name(name)
        with patch.object(Path, "lstat", return_value=SimpleNamespace(
                st_mode=app.stat.S_IFREG, st_file_attributes=0x400)):
            with self.assertRaises(ValueError):
                app.regular(Path("x"), False)
        with patch.object(Path, "lstat", return_value=SimpleNamespace(st_mode=app.stat.S_IFLNK)):
            with self.assertRaises(ValueError):
                app.regular(Path("x"), False)

    def test_corruption_is_detected(self):
        raw = self.lib.raw
        for name in ("original/docs/Wave64-Parity-725.pdf", "original/725/handoff.json",
                     "original/SHA256SUMS.txt", "index/records.jsonl", "core/W04455.txt",
                     "SHA256SUMS.txt"):
            def bad(item):
                blob = raw(item)
                return bytes([blob[0] ^ 1]) + blob[1:] if name == item else blob

            with self.subTest(name=name), patch.object(self.lib, "raw", bad):
                with self.assertRaises(ValueError):
                    self.lib.verify()

    def test_manifest_rewrite_and_duplicates(self):
        raw = app.Library.raw
        fake = list(self.lib.manifest.values())
        fake = [dict(row, sha256="0" * 64) if row["path"] == "core/W04455.txt"
                else row for row in fake]

        def rewritten(instance, name):
            if name == "MANIFEST.json":
                return json.dumps(fake).encode()
            return raw(instance, name)

        with patch.object(app.Library, "raw", rewritten):
            with self.assertRaisesRegex(ValueError, "固定版本"):
                app.Library(ROOT)
        with self.assertRaises(ValueError):
            app.sums(("a" * 64 + "  core/x.txt\n") * 2)
        with self.assertRaises(ValueError):
            app.by_id([{"path": "x"}, {"path": "x"}], "path")

    def test_missing_extra_and_line_count(self):
        files = set(self.lib.inventory())
        for altered in (files - {"core/W04455.txt"}, files | {"original/extra.md"}):
            with patch.object(self.lib, "inventory", return_value=altered):
                with self.assertRaisesRegex(ValueError, "新增或缺失"):
                    self.lib.verify()
        with patch.dict(self.lib.mss["W04455"], lines=100):
            with self.assertRaisesRegex(ValueError, "稿件原行数"):
                self.lib.show("W04455~1")

    def test_cli(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(app.main(["--root", str(ROOT), "stats", "--compact"]), 0)
            self.assertEqual(app.main(["show", "W99999", "--root", str(ROOT)]), 1)
        self.assertEqual(len(out.getvalue().splitlines()), 1)
        self.assertTrue(json.loads(out.getvalue())["ok"])
        self.assertFalse(json.loads(err.getvalue())["ok"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--root", type=Path, default=ROOT)
    args, rest = parser.parse_known_args()
    ROOT = args.root
    unittest.main(argv=[sys.argv[0]] + rest)
