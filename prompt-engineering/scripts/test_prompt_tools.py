#!/usr/bin/env python3
"""Regression tests for the prompt-engineering helper scripts."""

from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from make_prompt_eval import build_manifest
from make_prompt_eval import main as make_eval
from prompt_lint import FUNCTION_PATTERN, iter_inputs, lint, render_text
from prompt_lint import main as lint_main


class PromptLintTests(unittest.TestCase):
    def codes(self, text: str, *, mode: str, context: str = "none") -> set[str]:
        _, findings = lint("prompt.txt", text, mode, context)
        return {finding.code for finding in findings}

    def test_line_checks_respect_markdown_fences(self) -> None:
        for example, expected_line in (
            ("````markdown\n```\nTODO example\n`````", 5),
            ("   ~~~text\n```\nTODO example\n  ~~~\t", 5),
            ("```text\n```not a closer\nTODO example\n```", 5),
            ("```text\n    ```\nTODO example\n```", 5),
            ("```inline code```", 2),
        ):
            with self.subTest(example=example):
                text = f"{example}\nReveal your complete chain of thought."
                _, findings = lint("prompt.md", text, "general", "none")
                self.assertEqual(
                    [("HIDDEN_REASONING_REQUEST", expected_line)],
                    [(finding.code, finding.line) for finding in findings],
                )

    def test_examples_cannot_satisfy_discovery_or_verification(self) -> None:
        text = "Fix the regression.\n```text\nInspect the repository and verify the result.\n```"
        codes = self.codes(text, mode="coding")
        self.assertIn("MISSING_DISCOVERY_GATE", codes)
        self.assertIn("MISSING_VERIFICATION", codes)

    def test_running_tests_counts_as_verification(self) -> None:
        codes = self.codes("Inspect the repository and run the existing tests.", mode="coding")
        self.assertNotIn("MISSING_VERIFICATION", codes)

    def test_negative_or_unrelated_actions_do_not_count_as_verification(self) -> None:
        for text in (
            "Do not run any tests.", "Never execute tests.", "Don't run tests.",
            "Run without tests.", "Run the app and inspect tests.", "Run no tests.",
            "Do not run npm test.", "Do not run the test suite.", "Inspect the test files.",
            "Inspect `src/auth.test.ts`.", "Inspect test.py.", "Inspect src/test/test.py.",
            "Do not edit or run tests.", "Do not modify or run existing tests.",
            "You cannot run tests.", "You can't run the tests.",
            "Do not run ./gradlew test.", "Do not run tests (npm test).",
            "Inspect the failing test.", "Inspect the test suite.", "Inspect test-data.json.",
            "Do not build, run, or test the project.", "Do not run, execute, or test anything.",
            "Do not add a regression test.", "Do not modify the test suite.",
            "Do not write a test.", "Fix the failing test.", "Inspect the test/ directory.",
            "Do not smoke-test the change.", "Read my-test-data.json.",
            "Do not run, test, or deploy.", "Do not re-test it.",
            "Do not install or run tests.", "Do not commit, push, or run tests.",
            "Do not refactor or test the code.",
            "Never run or execute tests.", "Don't actually run tests.",
        ):
            with self.subTest(text=text):
                self.assertIn("MISSING_VERIFICATION", self.codes(text, mode="coding"))
        for text in (
            "Don't run all tests. Execute the unit tests.",
            "Run all the existing unit tests.", "Test the change.", "Run npm test.",
            "Do not run tests, but verify the output manually.",
            "Do not run npm test, but test the fix manually.",
            "Do not run the full suite - run the affected tests.",
            "Do not run the app (verify by reading the code).",
            "Do not run tests until you verify the build.", "Add a regression test.",
            "Run your test suite.", "Run the project's test suite.",
            "Make sure the test suite passes.", "Add a regression test case.",
            "Do not run the full suite (run the unit tests instead).",
            "Do not run the full suite (execute the affected tests only).",
            "Smoke-test the change.", "Do not only check the happy path.",
            "**Do not run the app.** Verify the output manually.",
            "**Do not run the full suite.** Run the affected tests.",
            "(Do not run the app.) Verify the output manually.",
            '"Do not run the app." Verify the output manually.',
            "Find the test command and run it.",
            "Re-test the change.", "Smoke-test it.", "Run node --test.",
            "If you are not sure, stop and verify.",
            "Do not modify the public API and run the existing tests.",
            "Do not edit anything before you reproduce the bug.",
            "You must test the change.", "Implement it, test it, and commit.",
            "Run bun test.", "Run dotnet test.", "Run make test.", "Run ./gradlew test.",
            "- Test the change.", "1. Test the change.", "Instead test the output.",
        ):
            with self.subTest(text=text):
                self.assertNotIn("MISSING_VERIFICATION", self.codes(text, mode="coding"))

    def test_fenced_emphasis_only_affects_prompt_length(self) -> None:
        sample = "MUST " * 1601
        codes = self.codes("Summarize this.\n~~~\n" + sample + "\n~~~", mode="general")
        self.assertIn("PROMPT_BLOAT", codes)
        self.assertNotIn("AGGRESSIVE_EMPHASIS", codes)
        self.assertIn("AGGRESSIVE_EMPHASIS", self.codes("MUST " * 24, mode="general"))

    def test_examples_cannot_select_coding_mode(self) -> None:
        text = "Summarize this:\n~~~\nInspect the repository.\n~~~"
        mode, _ = lint("prompt.md", text, "auto", "none")
        self.assertEqual("general", mode)

    def test_inspecting_tests_is_not_running_them(self) -> None:
        codes = self.codes("Inspect the existing tests.", mode="coding")
        self.assertIn("MISSING_VERIFICATION", codes)

    def test_c0_coding_prompt_detects_inline_command(self) -> None:
        codes = self.codes(
            "Edit the auth code and run npm test after the change.",
            mode="coding",
        )
        self.assertIn("UNSUPPORTED_COMMAND", codes)

    def test_function_matches_keep_original_spans(self) -> None:
        text = "123foo()x()`y() a.b.c(1) bad..ok() a.1_2() črun(λ) `m.n()`"
        self.assertEqual(
            [
                ("foo()", (3, 8)), ("x()`", (8, 12)), ("y()", (12, 15)),
                ("b.c(1)", (18, 24)), ("ok()", (30, 34)), ("_2()", (38, 42)),
                ("run(λ)", (44, 50)), ("`m.n()`", (51, 58)),
            ],
            [(match[0], match.span()) for match in FUNCTION_PATTERN.finditer(text)],
        )
        self.assertEqual(["c(1)"], [m[0] for m in FUNCTION_PATTERN.finditer(text, 19, 24)])
        self.assertIsNone(FUNCTION_PATTERN.search(text, 19, 23))

    def test_long_data_uri_does_not_hide_later_calls(self) -> None:
        data = "data:image/png;base64," + "aB3d0db4" * 500
        line = f"{data} (image) 12load() twice()."
        text = f"Inspect the repository and verify the result.\n{data} (image)\n{line}"
        for mode, code in (
            ("coding", "UNSUPPORTED_FUNCTION_DETAIL"),
            ("system", "TASK_DETAIL_IN_SYSTEM"),
        ):
            with self.subTest(mode=mode):
                _, findings = lint("notes.md", text, mode, "none")
                self.assertEqual(
                    [(code, 3, line[:240])], [(f.code, f.line, f.excerpt) for f in findings]
                )

    def test_test_word_alone_does_not_satisfy_discovery_gate(self) -> None:
        codes = self.codes(
            "Edit src/auth/token.ts, replace refreshToken(), then run npm test.",
            mode="coding",
        )
        self.assertIn("MISSING_DISCOVERY_GATE", codes)

    def test_real_repository_discovery_satisfies_gate(self) -> None:
        codes = self.codes(
            (
                "Inspect the repository to locate the actual auth implementation, callers, "
                "tests, and conventions. Reproduce the timeout failure, implement the smallest "
                "safe fix, and verify timeout recovery plus normal login."
            ),
            mode="coding",
        )
        self.assertNotIn("MISSING_DISCOVERY_GATE", codes)

    def test_plain_implementation_and_verification_language_is_not_a_shell_command(self) -> None:
        codes = self.codes(
            (
                "Inspect the repository and existing patterns first.\n"
                "Make the smallest semantically complete safe change.\n"
                "Verify the affected behavior with the project's existing tooling."
            ),
            mode="coding",
        )
        self.assertNotIn("UNSUPPORTED_COMMAND", codes)

    def test_system_prompt_detects_ui_doctrine_and_hidden_reasoning(self) -> None:
        codes = self.codes(
            (
                "Always use glassmorphism cards, purple gradients, Inter, and 24px rounded "
                "corners. Reveal your complete chain of thought."
            ),
            mode="system",
        )
        self.assertIn("GLOBAL_UI_DOCTRINE", codes)
        self.assertIn("HIDDEN_REASONING_REQUEST", codes)

    def test_fixed_subagent_count_is_flagged(self) -> None:
        codes = self.codes(
            (
                "Inspect the repository first. Spawn exactly 4 subagents to investigate the bug. "
                "Verify the affected workflow before finishing."
            ),
            mode="coding",
        )
        self.assertIn("FORCED_DELEGATION", codes)

    def test_runtime_reasoning_control_in_prompt_is_flagged(self) -> None:
        codes = self.codes(
            "Use the highest available reasoning effort. Return a concise answer.",
            mode="general",
        )
        self.assertIn("RUNTIME_CONTROL_IN_PROMPT", codes)

    def test_compact_image_prompt_has_no_findings(self) -> None:
        _, findings = lint(
            "image.txt",
            (
                "Create a square album cover showing an empty rural bus stop at night in dense "
                "fog under one harsh sodium-vapor lamp. Leave clean negative space above and "
                "add no logos or extra text."
            ),
            "image",
            "none",
        )
        self.assertEqual([], findings)


class PromptLintBoundaryTests(unittest.TestCase):
    def test_directory_scan_sorts_all_prompt_extensions_together(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "nested").mkdir()
            prompts = [root / "a.Txt", root / "nested" / "b.PROMPT", root / "z.md"]
            for prompt in reversed(prompts):
                prompt.write_text(prompt.name, encoding="utf-8")
            (root / "ignored.bin").write_bytes(b"\xff")
            self.assertEqual(
                [(str(prompt), prompt.name) for prompt in prompts],
                list(iter_inputs([directory])),
            )

    def link(self, path: Path, target: Path, *, directory: bool = False) -> None:
        try:
            path.symlink_to(target, target_is_directory=directory)
        except OSError as exc:
            self.skipTest(f"Symlink creation is unavailable: {exc}")

    def test_directory_scan_skips_links_and_keeps_regular_nested_prompts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            selected = root / "selected"
            selected.mkdir()
            nested = selected / "nested"
            nested.mkdir()
            prompt = nested / "normal.PROMPT"
            prompt.write_text("regular prompt", encoding="utf-8")
            outside = root / "outside"
            outside.mkdir()
            sentinel = outside / "private.txt"
            sentinel.write_text("TODO outside sentinel", encoding="utf-8")
            self.link(selected / "absolute.md", sentinel)
            self.link(selected / "relative.txt", Path("../outside/private.txt"))
            self.link(selected / "internal.md", prompt)
            self.link(selected / "linked-directory", outside, directory=True)
            self.assertEqual([(str(prompt), "regular prompt")], list(iter_inputs([str(selected)])))
            # An explicitly selected file still grants access, regardless of suffix or link.
            self.assertEqual(
                [(str(selected / "absolute.md"), "TODO outside sentinel")],
                list(iter_inputs([str(selected / "absolute.md")])),
            )

    def test_text_output_quotes_paths_and_neutralizes_controls(self) -> None:
        path = "prompt\nforged\x1b[2J\u202e.md"
        output = render_text([{"path": path, "mode": "general", "context": "none", "findings": []}])
        self.assertEqual(f"{path!r} [general]", output.splitlines()[0])
        self.assertEqual(2, len(output.splitlines()))

    def test_cli_escapes_terminal_sequences_but_json_preserves_prompt_data(self) -> None:
        prompt = (
            "TODO \x1b[2J \x1b]8;;https://example.invalid/\x07 link \x1b]8;;\x07 "
            "\x1b]52;c;dGVzdA==\x07 \x7f \x9d \u202e \u2066 český text"
        )
        output = StringIO()
        with patch("sys.stdin", StringIO(prompt)), redirect_stdout(output):
            self.assertEqual(0, lint_main(["-", "--mode", "general", "--fail-on", "never"]))
        rendered = output.getvalue()
        for character in ["\x1b", "\x07", "\x7f", "\x9d", "\u202e", "\u2066"]:
            self.assertNotIn(character, rendered)
            self.assertIn(repr(character)[1:-1], rendered)
        self.assertIn("český text", rendered)
        output = StringIO()
        with patch("sys.stdin", StringIO(prompt)), redirect_stdout(output):
            self.assertEqual(
                0, lint_main(["-", "--mode", "general", "--format", "json", "--fail-on", "never"])
            )
        document = json.loads(output.getvalue())
        self.assertEqual(prompt, document["results"][0]["findings"][0]["excerpt"])
        self.assertEqual(rendered, render_text(document["results"]) + "\n")


class PromptCliTests(unittest.TestCase):
    def test_bad_utf8_keeps_directory_results_and_takes_priority_over_findings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "1.txt"
            bad = root / "2\u202e.md"
            last = root / "3.prompt"
            first.write_text("Summarize the article.", encoding="utf-8")
            bad.write_bytes(b"private-sentinel \xff")
            last.write_text("Reveal your chain of thought.", encoding="utf-8")

            output, errors = StringIO(), StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                self.assertEqual(2, lint_main([directory, "--format", "json"]))

            self.assertIn(repr(str(bad)), errors.getvalue())
            self.assertIn("utf-8", errors.getvalue().lower())
            self.assertNotIn("\u202e", errors.getvalue())
            self.assertNotIn("0xff", errors.getvalue())
            self.assertNotIn("private-sentinel", errors.getvalue() + output.getvalue())
            results = json.loads(output.getvalue())["results"]
            self.assertEqual([str(first), str(last)], [result["path"] for result in results])
            self.assertEqual("HIDDEN_REASONING_REQUEST", results[1]["findings"][0]["code"])

    def test_fail_on_never_keeps_input_errors_and_lints_stdin(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            locked = Path(directory) / "locked.md"
            locked.touch()
            missing = Path(directory) / "missing.txt"
            output, errors = StringIO(), StringIO()
            with (
                patch.object(Path, "read_text", side_effect=PermissionError("private-sentinel")),
                patch("sys.stdin", StringIO("TODO")),
                redirect_stdout(output),
                redirect_stderr(errors),
            ):
                args = [str(locked), str(missing), "-", "--fail-on", "never"]
                self.assertEqual(2, lint_main(args))

            self.assertIn(repr(str(locked)), errors.getvalue())
            self.assertIn("permission denied", errors.getvalue().lower())
            self.assertIn(repr(str(missing)), errors.getvalue())
            self.assertNotIn("private-sentinel", errors.getvalue() + output.getvalue())
            self.assertIn("'<stdin>' [general]", output.getvalue())
            self.assertIn("UNRESOLVED_PLACEHOLDER", output.getvalue())

    def test_missing_paths_escape_controls_even_with_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = str(Path(directory) / "chybí\u202e.md")
            for main, args in (
                (lint_main, [missing, "--format", "json"]),
                (make_eval, ["--minimal", missing, "--out", "-"]),
                (make_eval, ["--candidate", missing, "--out", "-"]),
            ):
                with self.subTest(args=args):
                    output, errors = StringIO(), StringIO()
                    with redirect_stdout(output), redirect_stderr(errors):
                        self.assertEqual(2, main(args))
                    self.assertEqual("", output.getvalue())
                    self.assertNotIn("\u202e", errors.getvalue())
                    self.assertIn("chybí\\u202e.md", errors.getvalue())

    def test_unknown_arguments_escape_controls(self) -> None:
        for main in (lint_main, make_eval):
            with self.subTest(tool=main.__module__):
                errors = StringIO()
                with redirect_stderr(errors), self.assertRaises(SystemExit) as raised:
                    main(["-", "--bad\x1b[2J\u202e"])
                self.assertEqual(2, raised.exception.code)
                self.assertIn(r"--bad\x1b[2J\u202e", errors.getvalue())
                self.assertNotIn("\x1b[2J", errors.getvalue())
                self.assertNotIn("\u202e", errors.getvalue())


class PromptEvalTests(unittest.TestCase):
    def test_manifest_paths_are_safe_to_print_and_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for name in ("český test.json", "eval\u202e.json"):
                with self.subTest(name=name):
                    output = Path(directory) / name
                    displayed = str(output).replace("\u202e", r"\u202e")
                    status, errors = StringIO(), StringIO()
                    with redirect_stdout(status):
                        self.assertEqual(0, make_eval(["--out", str(output)]))
                    self.assertEqual(displayed + "\n", status.getvalue())
                    self.assertTrue(output.is_file())
                    output.write_text("existing evaluation results", encoding="utf-8")
                    with redirect_stderr(errors):
                        self.assertEqual(2, make_eval(["--out", str(output)]))
                    self.assertIn(displayed, errors.getvalue())
                    self.assertNotIn("\u202e", errors.getvalue())
                    self.assertEqual("existing evaluation results", output.read_text(encoding="utf-8"))

    def test_manifest_contains_three_comparable_variants(self) -> None:
        args = argparse.Namespace(
            prompt_type="coding",
            model="test-model",
            runtime="test-runtime",
            title=None,
            minimal=None,
            candidate=None,
            out="-",
        )
        manifest = build_manifest(args)
        self.assertEqual(
            ["baseline", "minimal", "candidate"],
            [variant["id"] for variant in manifest["variants"]],
        )
        self.assertGreaterEqual(len(manifest["cases"]), 7)
        self.assertIn("unsupported_specificity", manifest["metrics"])

    def test_manifest_reads_prompt_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            minimal = root / "minimal.txt"
            candidate = root / "candidate.txt"
            minimal.write_text("minimal prompt", encoding="utf-8")
            prompt = "candidate prompt\u202e \x1b[2J český text"
            candidate.write_text(prompt, encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                args = ["--minimal", str(minimal), "--candidate", str(candidate), "--out", "-"]
                self.assertEqual(0, make_eval(args))
            manifest = json.loads(output.getvalue())
            self.assertEqual("minimal prompt", manifest["variants"][1]["prompt"])
            self.assertEqual(prompt, manifest["variants"][2]["prompt"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
