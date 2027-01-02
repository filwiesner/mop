"""Checks that `verify` notices problems. It runs these itself."""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

import calls
from common import Failed, ROOT
import projects

SCRIPTS = {"kotlin": ["Calls.java", "calls.sh", "jars.sh"], "swift": ["calls.sh"]}


class Calls(unittest.TestCase):
    """Each test has its own copy of the fixtures."""

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.languages = []
        for name, scripts in SCRIPTS.items():
            to = Path(folder.name) / "languages" / name / "compare"
            shutil.copytree(ROOT / "languages" / name / "compare/calls", to / "calls")
            for script in scripts:
                shutil.copy(ROOT / "languages" / name / "compare" / script, to)
            self.languages.append(calls.Language(name, scripts, Path(folder.name)))

    def edit(self, path, old, new):
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def fails(self, language, said):
        with self.assertRaisesRegex(Failed, said):
            calls.check(language)

    def test_saved_answers_fit(self):
        for language in self.languages:
            self.assertIn(" 0 wrong", calls.check(language)[0])

    def test_wrong_target_fails(self):
        for language in self.languages:
            name, call = self.resolved(language)
            self.edit(language.calls / "expected.txt", "\t".join(call), "\t".join(call) + "9")
            self.fails(language, f"wrong function in {language.name}:\n  {name}/{call.place} .*: it is to {call.target}9, and mop says {call.target}")

    def resolved(self, language):
        """A call that mop is right about, and its folder."""
        for name, folder in language.read().folders.items():
            facts, said = (calls.run(calls.MOP, "facts", language.calls / name, *more) for more in ([], ["--calls"]))
            for call in folder.calls:
                place = call.place.replace(":", "\t", 1)
                one = [line for line in said.splitlines() if f"/{place}\t" in "/" + line]
                if calls.compare(facts, "\n".join(one), [call]).right:
                    return name, call
        self.fail(f"mop resolves nothing in {language.name}")

    def test_changed_code_is_stale(self):
        for language in self.languages:
            file = next((language.calls / "basics").iterdir())
            file.write_text(file.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            self.fails(language, "basics: its code changed")

    def test_new_and_removed_folders_are_stale(self):
        for language in self.languages:
            (language.calls / "basics").rename(language.calls / "renamed")
            self.fails(language, "(?s)renamed: it's new.*basics: it's gone")

    def test_changed_scripts_are_stale(self):
        for language in self.languages:
            self.edit(language.compare / "calls.sh", "set -eu", "set -u")
            self.fails(language, "basics: the scripts that ask the compiler changed")

    def test_another_compiler_is_stale(self):
        for language in self.languages:
            with mock.patch.object(language, "compiler", return_value="Another 1.0"):
                self.fails(language, "basics: the compiler is Another 1.0")

    def test_edited_answers_fail_when_the_compiler_is_asked(self):
        for language in self.languages:
            answers = {name: list(f.calls) for name, f in language.read().folders.items()}
            self.edit(language.calls / "expected.txt", "\t".join(answers["basics"][0]), "\t".join(answers["basics"][1]))
            with mock.patch.object(language, "compile", return_value=answers), self.assertRaisesRegex(Failed, "only from the compiler"):
                calls.verify_expected(language)

    def test_unresolved_calls_are_listed_without_failing(self):
        for language in self.languages:
            first = (language.calls / "unresolved.txt").read_text(encoding="utf-8").splitlines()[0]
            self.edit(language.calls / "unresolved.txt", first + "\n", "")
            summary, notes = calls.check(language)
            self.assertIn("(1 changed)", summary)
            self.assertIn(f"not resolved anymore, or new: {first}", notes)


class Findings(unittest.TestCase):
    def test_changes(self):
        self.assertEqual(projects.changes(["a", "b"], ["b", "a"], "gone", "new"), "")
        self.assertEqual(projects.changes(["a", "a"], ["a", "b"], "gone", "new"), "  gone: a\n  new: b")


if __name__ == "__main__":
    unittest.main()
