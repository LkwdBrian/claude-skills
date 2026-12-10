import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "check_words.py")
spec = importlib.util.spec_from_file_location("check_words", SCRIPT)
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

WORDS = set("the a boy walk big go to home i can not do will be and run happy child say good bad he she love dog is it see".split())


def run(text, **kw):
    return cw.check(text, WORDS, **kw)


class CheckWords(unittest.TestCase):
    def test_plain_text_passes(self):
        total, missing, _ = run("The boy can go home.")
        self.assertEqual(missing, {})
        self.assertEqual(total, 5)

    def test_unlisted_word_fails_with_line(self):
        _, missing, _ = run("The boy can go home.\nHe saw an elephant.")
        self.assertEqual(sorted(missing), ["elephant"])
        self.assertEqual(missing["elephant"], [2])

    def test_regular_forms(self):
        _, missing, forms = run("The dogs walked. He was running. A bigger boy. She was happily home.")
        self.assertEqual(missing, {})
        self.assertEqual(forms["dogs"], "dog")
        self.assertEqual(forms["walked"], "walk")
        self.assertEqual(forms["running"], "run")
        self.assertEqual(forms["bigger"], "big")
        self.assertEqual(forms["happily"], "happy")

    def test_irregular_forms(self):
        _, missing, forms = run("The children went home.")
        self.assertEqual(missing, {})
        self.assertEqual(forms["children"], "child")
        self.assertEqual(forms["went"], "go")

    def test_pronouns_and_articles(self):
        w = WORDS | {"you", "they", "this", "a"}
        _, missing, _ = cw.check("Your dog and their dog see an old dog. These are good.", w | {"old"})
        self.assertEqual(missing, {})

    def test_loose_suffixes_rejected(self):
        # "your" must not pass as "you"+r, "server" is flagged as a derived form to review
        _, missing, _ = cw.check("your", {"you"})
        self.assertEqual(missing, {})  # via pronoun table
        _, missing, _ = cw.check("hunter", {"hun"})
        self.assertEqual(sorted(missing), ["hunter"])

    def test_exact_mode_rejects_forms(self):
        _, missing, _ = run("The dogs walked.", exact=True)
        self.assertEqual(sorted(missing), ["dogs", "walked"])

    def test_contractions(self):
        _, missing, _ = run("I don't see it. I can't go. He won't run. It's big.")
        self.assertEqual(missing, {})

    def test_names_relaxed_only(self):
        _, missing, _ = run("The boy can go to Paris.")
        self.assertEqual(sorted(missing), ["paris"])
        _, missing, _ = run("The boy can go to Paris.", relaxed=True)
        self.assertEqual(missing, {})
        _, missing, _ = run("Paris is big.", relaxed=True)
        self.assertEqual(sorted(missing), ["paris"])

    def test_acronyms_relaxed(self):
        _, missing, _ = run("The boy can see NASA.", relaxed=True)
        self.assertEqual(missing, {})

    def test_code_and_urls_skipped(self):
        text = "The boy can go.\n```\nelephant()\n```\nSee `giraffe` go https://example.org/zebra"
        _, missing, _ = run(text)
        self.assertEqual(missing, {})

    def test_digits_ignored(self):
        _, missing, _ = run("The boy is 12 and can go.")
        self.assertEqual(missing, {})

    def test_cli_exit_codes_and_wordlist_formats(self):
        with tempfile.TemporaryDirectory() as d:
            wl = os.path.join(d, "list.txt")
            open(wl, "w").write("# comment\nthe, boy, can\ngo\n")
            ok = os.path.join(d, "ok.txt")
            bad = os.path.join(d, "bad.txt")
            open(ok, "w").write("The boy can go.")
            open(bad, "w").write("The boy can fly.")
            base = [sys.executable, "-I", SCRIPT, "--wordlist", wl]
            self.assertEqual(subprocess.run(base + [ok], capture_output=True).returncode, 0)
            r = subprocess.run(base + [bad], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("fly", r.stdout)
            missing_list = subprocess.run([sys.executable, "-I", SCRIPT, "--wordlist", os.path.join(d, "nope.txt"), ok], capture_output=True)
            self.assertEqual(missing_list.returncode, 2)


if __name__ == "__main__":
    unittest.main()
