"""python3 -m unittest: made-up rows only."""

import csv
import os
import tempfile
import unittest

from merge import BITWARDEN_FIELDS, merge


def row(name, **more):
    base = dict.fromkeys(BITWARDEN_FIELDS, "")
    base.update(type="login", reprompt="0", name=name, login_uri="https://shop.example", login_username="anna", login_password="x" * 12)
    base.update(more)
    return base


class MergeTest(unittest.TestCase):
    def run_merge(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            source, target = os.path.join(folder, "in.csv"), os.path.join(folder, "out.csv")
            with open(source, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=BITWARDEN_FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            counts = merge(source, target)
            with open(target, newline="", encoding="utf-8") as f:
                return counts, list(csv.DictReader(f))

    def test_the_kept_entry_takes_over_the_notes_and_the_code_of_the_removed_one(self):
        counts, out = self.run_merge([row("Shop", notes="mine"), row("Shop (anna@shop.example)", notes="ask Bela", login_totp="CODE-A", folder="Home", favorite="1")])
        self.assertEqual(counts, (2, 1, 0))
        self.assertEqual(out[0]["name"], "Shop")
        self.assertEqual(out[0]["notes"], "mine\nask Bela")
        self.assertEqual((out[0]["login_totp"], out[0]["folder"], out[0]["favorite"]), ("CODE-A", "Home", "1"))

    def test_the_same_note_stands_once(self):
        _, out = self.run_merge([row("Shop", notes="same"), row("Shop 2", notes="same")])
        self.assertEqual(out[0]["notes"], "same")

    def test_two_different_codes_are_both_kept_and_counted(self):
        counts, out = self.run_merge([row("A", login_totp="CODE-A"), row("B", login_totp="CODE-B"), row("C", notes="no code")])
        self.assertEqual(counts, (3, 2, 1))
        self.assertEqual([r["login_totp"] for r in out], ["CODE-A", "CODE-B"])
        self.assertEqual(out[0]["notes"], "no code")

    def test_another_password_is_another_login(self):
        counts, _ = self.run_merge([row("A"), row("B", login_password="y" * 12)])
        self.assertEqual(counts, (2, 2, 0))


if __name__ == "__main__":
    unittest.main()
