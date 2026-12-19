# Contributing to Prompt Engineering Skill

Anyone can contribute code, tests, documentation and fixes. You do not need collaborator access.

## Before you start

Search existing issues and PRs. For a small fix, fork the repository, branch from `main`, and open a PR. For a new feature, a permission change or a substantial redesign, open an issue first and agree on the scope with a maintainer.

## Build and verify

Start with the [README](README.md) for the applicable setup and distribution. Test the changed behavior and check one nearby case that should stay the same. Add a regression test when practical.

For a changed prompt rule, supply one synthetic input where the rule helps and another where it should leave the answer alone. Record the observed outputs without exporting private conversations.

### Project-specific checks and constraints

- Open an issue first for large or structural changes.
- Keep instructions practical and directly useful for real agent workflows.
- Avoid vague prompt engineering theory with no operational value.
- Add realistic examples when changing behavior, templates, or prompt patterns.
- Keep compatibility with ChatGPT, Codex, Claude, Claude Code, and similar agent workflows where possible.

Check the Python helpers with `uvx --from ty==1.0.0 ty check` from the repository root.

## What to put in the PR

Submit one reviewable change. Explain the problem, link the issue if there is one, and describe the observed result before and after the change. List commands or manual steps and their results, not just “tested.” Name anything you could not verify. Do not mix in unrelated refactors or generated files.

## Review and AI-assisted work

A human maintainer reviews external contributions and decides what merges. Passing checks alone is not approval. You are responsible for every line you submit, including AI-assisted changes: read the diff, run the relevant checks yourself and respond to review. Please do not send speculative bulk fixes or repeated variants of the same PR.

## Security and licensing

Report sensitive issues privately as described in [SECURITY.md](SECURITY.md).

Use synthetic or public fixtures. Remove credentials, signing files and personal data from logs and screenshots. Only submit material you have the right to contribute under the repository’s applicable terms. The [MIT license](LICENSE) covers the project’s original work; third-party code and assets keep their own licenses and attribution.
