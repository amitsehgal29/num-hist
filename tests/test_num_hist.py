import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import num_hist


def run(args, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    old = sys.stdin
    sys.stdin = io.StringIO(stdin)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = num_hist.main(args)
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


class NumHistTests(unittest.TestCase):
    def test_sample_file(self):
        code, out, err = run(["--bins", "4", str(ROOT / "samples" / "latencies.txt")])
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "bin\tstart\tend\tcount\tshare_pct")
        self.assertEqual(len(lines), 5)
        counts = [int(line.split("\t")[3]) for line in lines[1:]]
        summary = json.loads(err)
        self.assertEqual(sum(counts), summary["values"])
        self.assertEqual(summary["values"], 19)
        self.assertEqual(summary["skipped"], 1)
        self.assertEqual(summary["min"], 12)
        self.assertEqual(summary["max"], 88)

    def test_max_goes_in_last_bin(self):
        rows = num_hist.histogram([0, 1, 2, 3, 4], 2)
        self.assertEqual(sum(row["count"] for row in rows), 5)
        self.assertEqual(rows[-1]["count"], 3)
        self.assertTrue(rows[-1]["closed_end"])

    def test_constant_values(self):
        rows = num_hist.histogram([7, 7, 7], 4)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["count"], 3)

    def test_negative_values(self):
        rows = num_hist.histogram([-4, -2, 0, 2], 2)
        self.assertEqual(sum(row["count"] for row in rows), 4)
        self.assertEqual(rows[0]["start"], -4)

    def test_bad_bins(self):
        code, _, err = run(["--bins", "0", "-"], stdin="1\n2\n")
        self.assertEqual(code, 2)
        self.assertIn("--bins", err)

    def test_no_numbers(self):
        code, _, err = run(["-"], stdin="abc\n# comment\n")
        self.assertEqual(code, 2)
        self.assertIn("no numeric", err)

    def test_non_finite(self):
        code, _, err = run(["-"], stdin="1\nnan\n")
        self.assertEqual(code, 2)
        self.assertIn("not a finite", err)

    def test_missing_file(self):
        code, _, err = run([str(ROOT / "samples" / "missing.txt")])
        self.assertEqual(code, 2)
        self.assertIn("error:", err)

    def test_cli_process(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "num_hist.py"), str(ROOT / "samples" / "latencies.txt")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertTrue(proc.stdout.startswith("bin\tstart\tend\tcount\tshare_pct\n"))


if __name__ == "__main__":
    unittest.main()
