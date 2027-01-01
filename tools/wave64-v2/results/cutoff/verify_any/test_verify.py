"""Regression tests for the local exact verifier. No third-party tools."""
import hashlib
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
FILE = Path(__file__).with_name("verify.py").resolve()
SPEC = importlib.util.spec_from_file_location("s237_offline_verify", FILE)
v = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(v)


def no_pairs(n):
    return dict(schema="s237-v1", N=n, mode="real", status="no_pairs")


def certificate(n, d, weights, dual, mode="integer", den=1):
    return dict(schema="s237-v1", N=n, mode=mode, status="proved", D=d,
                weights=weights, den=den, dual=dual)


GOOD = certificate(32, 3, [0, 2, 0, 2], [[1, 1], [3, -1]])
REAL = certificate(50, 3, [0, 3, 3, 0, 4], [[1, 1], [3, -1]], "real", 2)


class VerificationTests(unittest.TestCase):
    def reject(self, obj, pattern):
        with self.assertRaisesRegex(v.Rejected, pattern):
            v.verify(obj)

    def test_first_item(self):
        result = v.verify(certificate(8, 1, [0, 0], [[1, 1]]))
        self.assertEqual(result["checked_prefix"], 0)
        self.assertEqual(result["prime_weight_lower"], [2, 1])
        self.assertEqual(v.verify(certificate(20, 1, [0, 1, 0], [[1, 1]]))[
            "prime_weight_lower"], [1, 1])

    def test_empty_rows_and_no_prime(self):
        for n in (2, 4, 6, 16):
            result = v.verify(no_pairs(n))
            self.assertIsNone(result["D"])
            self.assertEqual(result["rows"], int(n == 16))

    def test_integer_examples(self):
        for cert in (GOOD, certificate(54, 5, [0, 2, 0, 2], [[1, 1], [5, -1]]),
                     certificate(50, 3, [0, 2, 2, 0, 1], [[1, 1], [3, -1]])):
            result = v.verify(cert)
            self.assertEqual(result["prime_weight_lower"], [2, 1])
            self.assertEqual(result["integer_cutoff"], cert["D"])
            self.assertEqual(result["real_cutoff"], cert["D"])

    def test_one_rational_mode(self):
        result = v.verify(REAL)
        self.assertEqual(result["real_cutoff"], 3)
        self.assertIsNone(result["integer_cutoff"])
        self.reject(dict(REAL, mode="integer"), "den=1")
        self.assertEqual(v.verify(dict(GOOD, mode="real"))["integer_cutoff"], 3)

    def test_scaled_dual(self):
        result = v.verify(dict(GOOD, dual=[[1, 7], [3, -7]]))
        self.assertEqual(result["prime_weight_lower"], [2, 1])
        self.assertEqual(result["separation_gap"], 14)

    def test_extra_keys_and_missing_fields(self):
        for key in ["P_weight", "D_real", "witness", "D_prev", "bound", "_", "Ν"]:
            self.reject({**GOOD, key: 2}, "unexpected or missing")
        for key in GOOD:
            self.reject({k: x for k, x in GOOD.items() if key != k}, "missing")

    def test_no_pairs_lies(self):
        self.reject(no_pairs(32), "contradicted")
        self.reject(dict(no_pairs(16), D=1), "unexpected")
        self.reject(dict(no_pairs(16), weights=[0]), "unexpected")
        self.reject(certificate(16, 1, [0], [[1, 1]]), "no prime")
        self.reject(dict(no_pairs(16), status="unknown", reason="runtime"), "not a proof")

    def test_fields(self):
        for field, options, error in (
            ("N", [32.0, 31, 0, -2, "32", True], "positive even"),
            ("D", [-1, 0, 3.0, "3", True, 14], "invalid D"),
            ("den", [0, -1, "1", 1.0, True], "positive integer"),
            ("schema", [1, None, "s237-v2"], "schema"),
            ("mode", ["INTEGER", "both", 0], "mode"),
            ("status", ["accepted", "partial"], "unrecognized"),
        ):
            for value in options:
                with self.subTest(field=field, value=value):
                    self.reject({**GOOD, field: value}, error)

    def test_wrong_weights(self):
        for values, error in (([0, 2, 0], "length"), ({"0": 1}, "length"),
                              ([1, 1, 0, 2], "prime mass"), ([0, 1, 0, 2], "d=1"),
                              ([0, 3, 0, 1], "bad weight"), ([0, -1, 0, 2], "bad weight"),
                              ([False, 2, 0, 2], "bad weight"), ([0, "2", 0, 2], "bad weight")):
            self.reject(dict(GOOD, weights=values), error)
        self.reject(dict(GOOD, D=4, dual=[[1, 1], [4, -1]]), "d=3")

    def test_wrong_duals(self):
        for bad, message in (
            ([], "bad dual"), ({"1": 1}, "bad dual"), ([[1, 1, 2]], "expected"),
            ([[0, 1]], "indices"), ([[1, 1], [1, -1], [3, -1]], "indices"),
            ([[1, 1], [4, -1]], "indices"), ([[3, -1], [1, 1]], "indices"),
            ([[1, 1], [3, 0]], "coefficients"), ([[1, 1], [3, True]], "coefficients"),
            ([[1, 1]], "last dual"), ([[1, 1], [3, 1]], "strictly separate"),
            ([[1, 1], [3, -2]], "strictly separate"),
        ):
            self.reject(dict(GOOD, dual=bad), message)

    def test_duplicate_and_bad_json(self):
        for data in (b'{"N":8,"N":8}', br'{"N":8,"\u004e":16}', b'{"x":{"a":1,"a":3}}',
                     b'{"N":8.0}', b'{"N":8e0}', b'{"N":NaN}', b'{"N":Infinity}',
                     b'{"N":8}{}', b'\xff'):
            with self.assertRaises(ValueError):
                v.parse(data)

    def test_cli_io(self):
        raw = json.dumps(REAL, separators=(",", ":")).encode()

        def run(*options):
            command = [sys.executable, "-I", "-B", str(FILE), "-", *options]
            return subprocess.run(command, input=raw, capture_output=True, check=False)

        result = run("--N", "50", "--mode", "real", "--sha256", hashlib.sha256(raw).hexdigest())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["verified"])
        for option, value in (("--N", "32"), ("--mode", "integer"), ("--sha256", "0" * 64),
                              ("--max-bytes", "20"), ("--max-n", "10")):
            result = run(option, value)
            self.assertEqual(result.returncode, 1, result)
            self.assertFalse(json.loads(result.stderr)["verified"])
            self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
