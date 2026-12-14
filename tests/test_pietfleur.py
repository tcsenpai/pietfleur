"""End-to-end tests for pietfleur across npiet and pietcc."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIETFLEUR_PNG = ROOT / "pietfleur.png"
PIETFLEUR_ART_PNG = ROOT / "pietfleur_art.png"
PIETFLEUR_SH = ROOT / "pietfleur.sh"

SOFT_CONS = "flmnrschv"
VOWELS = "aeiouy"


def _expected_sigil(r1: int, r2: int) -> str:
    def syl(r: int, upper: bool) -> tuple[str, int]:
        c = SOFT_CONS[r % 9]
        r //= 9
        v = VOWELS[r % 6]
        r //= 6
        return (c.upper() if upper else c) + v, r

    s1, r1 = syl(r1, True)
    s2, r1 = syl(r1, False)
    s3, r1 = syl(r1, False)
    nnn = 100 + (r2 % 900)
    r2 //= 900
    s4, r1 = syl(r1, True)
    s5, r1 = syl(r1, False)
    hx = "".join("0123456789abcdef"[(r2 >> (4 * i)) & 0xF] for i in range(4))
    return f"kf_{s1}{s2}{s3}-{nnn}-{s4}{s5}-{hx}"


def _expected_quartz(r1: int, r2: int) -> str:
    nn = 10 + (r2 % 90)
    c1 = SOFT_CONS[r1 % 9].upper(); r1 //= 9
    v1 = VOWELS[r1 % 6]; r1 //= 6
    c2 = SOFT_CONS[r1 % 9]; r1 //= 9
    v2 = VOWELS[r1 % 6]
    word = f"{c1}{v1}{c2}{v2}"
    return f"kf_{word}{nn}.{nn}{word[::-1]}"


def _expected_lace(r1: int, r2: int) -> str:
    chars = []
    for _ in range(3):
        chars.append(SOFT_CONS[r1 % 9]); r1 //= 9
        chars.append(VOWELS[r1 % 6]); r1 //= 6
    word = "".join(chars)
    hx = "".join("0123456789abcdef"[(r2 >> (4 * i)) & 0xF] for i in range(4))
    return f"kf_{word}-{word[::-1]}-{hx}"


def _expected_mantra(r1: int, r2: int) -> str:
    def word(r: int) -> tuple[str, int]:
        c1 = SOFT_CONS[r % 9].upper(); r1_ = r // 9
        v1 = VOWELS[r1_ % 6]; r1_ //= 6
        c2 = SOFT_CONS[r1_ % 9]; r1_ //= 9
        v2 = VOWELS[r1_ % 6]; r1_ //= 6
        return f"{c1}{v1}{c2}{v2}", r1_

    w1, r1 = word(r1)
    w2, r1 = word(r1)
    hx = "".join("0123456789abcdef"[(r2 >> (4 * i)) & 0xF] for i in range(4))
    return f"kf_{w1}-{w1}-{w2}-{hx}"


def _strip_pietcc_interp(raw: str) -> str:
    marker = "\nExecutionState {"
    if marker in raw:
        raw = raw.split(marker, 1)[0]
    return raw.replace("Enter number: ", "")


class TestPietfleur(unittest.TestCase):
    def _run_all(self, stdin_text: str) -> dict[str, str]:
        r_npiet = subprocess.run(
            ["npiet", "-q", str(PIETFLEUR_PNG)],
            input=stdin_text,
            text=True,
            capture_output=True,
            check=True,
            timeout=15,
        ).stdout
        r_art = subprocess.run(
            ["npiet", "-q", str(PIETFLEUR_ART_PNG)],
            input=stdin_text,
            text=True,
            capture_output=True,
            check=True,
            timeout=15,
        ).stdout
        r_pietcc_i = _strip_pietcc_interp(
            subprocess.run(
                ["pietcc", "-s", "1", "-i", str(PIETFLEUR_PNG)],
                input=stdin_text,
                text=True,
                capture_output=True,
                check=True,
                timeout=15,
            ).stdout
        )
        return {
            "npiet": r_npiet,
            "npiet_art": r_art,
            "pietcc_interp": r_pietcc_i,
        }

    def test_pietcc_emits_llvm_ir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_base = Path(tmp) / "pietfleur"
            subprocess.run(
                ["pietcc", "-s", "1", "--emit-llvm", str(PIETFLEUR_PNG), "-o", str(out_base)],
                check=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
            ll_file = Path(f"{out_base}.ll")
            self.assertTrue(ll_file.exists() and ll_file.stat().st_size > 0)

    def test_all_four_modes_exact_reference(self) -> None:
        pairs = [(123456789, 987654321), (42424242, 314159265)]
        specs = [
            (1, _expected_sigil),
            (2, _expected_quartz),
            (3, _expected_lace),
            (4, _expected_mantra),
        ]
        for mode, ref_fn in specs:
            with self.subTest(mode=mode):
                nums = "\n".join(f"{r1}\n{r2}" for r1, r2 in pairs)
                stdin_text = f"{mode}\n{len(pairs)}\n{nums}\n"
                expected = "\n".join(ref_fn(r1, r2) for r1, r2 in pairs) + "\n"
                results = self._run_all(stdin_text)
                for engine, out in results.items():
                    self.assertEqual(out, expected, f"Mode {mode} mismatch on {engine}")

    def test_shell_wrapper_live_urandom_entropy(self) -> None:
        r = subprocess.run(
            [str(PIETFLEUR_SH), "--mode", "quartz", "--count", "3", "--engine", "npiet"],
            text=True,
            capture_output=True,
            check=True,
            timeout=15,
        )
        lines = r.stdout.strip().splitlines()
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertRegex(line, r"^kf_[A-Z][a-z]{3}[1-9][0-9]\.[1-9][0-9][a-z]{3}[A-Z]$")
            body = line[3:]
            left, right = body.split(".")
            self.assertEqual(left[:4], right[2:][::-1])
            self.assertEqual(left[4:], right[:2])


if __name__ == "__main__":
    unittest.main()
