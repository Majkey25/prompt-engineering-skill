# Prompt Engineering Skill

A reusable skill for creating, improving, auditing, and documenting prompts for ChatGPT, Codex, Claude Code, Cursor, Copilot agents, and similar AI workflows.

It turns vague requests into clear prompt contracts: objective, context, task, constraints, output format, verification, and failure handling. The skill is source-backed and treats prompts as maintainable artifacts, not magic wording.

![License](https://img.shields.io/github/license/Majkey25/prompt-engineering-skill)
![Last Commit](https://img.shields.io/github/last-commit/Majkey25/prompt-engineering-skill)
![Issues](https://img.shields.io/github/issues/Majkey25/prompt-engineering-skill)
![Stars](https://img.shields.io/github/stars/Majkey25/prompt-engineering-skill?style=social)
![Forks](https://img.shields.io/github/forks/Majkey25/prompt-engineering-skill?style=social)
![Skill](https://img.shields.io/badge/skill-prompt%20engineering-blueviolet)
![ChatGPT](https://img.shields.io/badge/ChatGPT-compatible-10a37f)
![Codex](https://img.shields.io/badge/Codex-compatible-412991)
![Claude%20Code](https://img.shields.io/badge/Claude%20Code-compatible-cc785c)

## What it does

- Creates strong prompts from rough ideas
- Rewrites weak prompts into clear task briefs
- Audits prompts for ambiguity, missing context, hidden assumptions, and weak success criteria
- Distinguishes a review, a rewrite in chat, a file edit and publication. See the [scope regression cases](./prompt-engineering/references/task-contract-examples.md#action-boundaries).
- Creates prompts for coding agents, research agents, RAG systems, extraction/classification, writing, and workflows
- Routes coding prompts by available evidence instead of inventing repository details
- Covers system/developer prompts, general tasks, and image/video generation
- Audits conflicting instruction stacks and preserves real approval boundaries
- Checks source access, separates prompt text from runtime controls, and matches verification to risk
- Includes a full video-source audit and practical examples for artifacts, updates, follow-ups, rewrites, and coding fixes
- Documents what a best-practice prompt should look like
- Builds reusable agent instruction files without bloated prompt folklore
- Adds eval/check criteria so prompt quality can be measured
- Supports token-efficient style only when useful or requested

## Core idea

Start with the shortest complete contract that defines the result and how to check it. Compare important prompts on the actual target runtime; concise wording alone does not prove quality.

Choose only the fields the task needs:

1. Objective
2. Context and source data
3. Task and deliverable
4. Constraints and non-goals
5. Output format or schema
6. Examples, only when needed
7. Process or tool-use guidance
8. Verification or evaluation criteria
9. Failure and uncertainty policy
10. Style and length controls

The full researched blueprint lives in [`prompt-engineering/references/best-prompt-blueprint.md`](./prompt-engineering/references/best-prompt-blueprint.md).

## Why this skill is different

Use task-specific contracts and evidence instead of stock phrases.

It combines primary provider guidance and research with explicit source-review dates. It avoids stale generic rules like always forcing visible chain-of-thought or stuffing every prompt with persona language.

For reasoning models, it prefers simple direct prompts, internal validation, concise rationale when useful, and explicit success criteria. For important prompts, it pushes eval cases and iteration instead of guessing.

## Installation

### ChatGPT

1. Download this repository as a ZIP.
2. Upload the `prompt-engineering/` folder through ChatGPT Skills.
3. Enable the skill in your workspace.

### Codex

Install directly from the skill directory URL:

```bash
$skill-installer install https://github.com/Majkey25/prompt-engineering-skill/tree/main/prompt-engineering
```

If your environment exposes a skill installer through `npx`, this can also work:

```bash
npx skill-installer install https://github.com/Majkey25/prompt-engineering-skill/tree/main/prompt-engineering
```

You can also tell the agent: "Install the prompt-engineering skill from this repo URL."

### Claude Code

Copy the skill folder to one of these locations:

- Project-level: `.claude/skills/prompt-engineering/`
- User-level: `~/.claude/skills/prompt-engineering/`

## Usage examples

- "Improve this prompt for a coding agent so it can implement the feature safely."
- "Turn these rough notes into a clean prompt for Codex."
- "Audit this prompt and tell me what context is missing."
- "Rewrite this prompt so Claude Code can modify the repo without breaking existing behavior."
- "Create a reusable prompt template for bug fixing."
- "Create a research prompt with citations, contradiction handling, and current-source rules."
- "Create a JSON extraction prompt with schema, null handling, and confidence rules."
- "Document how the best prompt should look and why."

## Example

Weak prompt:

```text
Make my repo better.
```

Better prompt contract:

```text
# Objective
Fix the highest-impact issue blocking the current app from running correctly.

# Context
Use the repository files, scripts, configs, and logs as evidence. Do not guess the stack.

# Task
Inspect the repo, identify the concrete blocker, fix the root cause, and verify the changed workflow live.

# Constraints
- Keep changes minimal.
- Preserve existing behavior outside the fix.
- Do not add dependencies unless required and justified.
- Do not claim done without exact verification evidence.

# Verification
Run the app or relevant command, test the changed path, test one nearby old path, and report exact commands/results.

# Output
Return summary, files changed, verification run, blockers, and remaining risks.
```

## How to test a prompt revision

Take a request such as “fix the failing test.” Add one case where the implementation is wrong and another where the assertion is stale. Decide what evidence should distinguish them before comparing revisions.

```mermaid
flowchart TD
    Draft["Draft prompt"] --> Lint["Lint the prompt file"]
    Lint --> Edit["Review wording and constraints"]
    Edit --> Cases["Run the same cases with both versions"]
    Cases --> Pass{"Did the response use the right evidence?"}
    Pass -->|No| Edit
    Pass -->|Yes| Keep["Keep the revision and regression cases"]
```

[The linter](prompt-engineering/scripts/prompt_lint.py) checks the text. [The eval generator](prompt-engineering/scripts/make_prompt_eval.py) creates a starting manifest. Fill in the cases and inspect the outputs yourself. A clean lint result cannot tell you whether the model diagnosed the right fault.

## Reference map

| Need | Reference |
|---|---|
| Best prompt structure | [`best-prompt-blueprint.md`](./prompt-engineering/references/best-prompt-blueprint.md) |
| Universal prompt template | [`universal-prompt-framework.md`](./prompt-engineering/references/universal-prompt-framework.md) |
| Coding-agent prompts | [`coding-agent-prompts.md`](./prompt-engineering/references/coding-agent-prompts.md) |
| Coding context calibration | [`coding-context-calibration.md`](./prompt-engineering/references/coding-context-calibration.md) |
| Prompt type routing | [`prompt-type-router.md`](./prompt-engineering/references/prompt-type-router.md) |
| System/developer prompts | [`system-prompt-architecture.md`](./prompt-engineering/references/system-prompt-architecture.md) |
| General tasks | [`general-task-prompts.md`](./prompt-engineering/references/general-task-prompts.md) |
| Image and video prompts | [`image-video-prompts.md`](./prompt-engineering/references/image-video-prompts.md) |
| Instruction-stack audit | [`instruction-audit.md`](./prompt-engineering/references/instruction-audit.md) |
| Runtime calibration | [`runtime-calibration.md`](./prompt-engineering/references/runtime-calibration.md) |
| Practical task contracts | [`task-contract-examples.md`](./prompt-engineering/references/task-contract-examples.md) |
| Video analysis and source decisions | [`video-xfhbepnyiks-audit.md`](./prompt-engineering/references/video-xfhbepnyiks-audit.md) |
| Research-backed rules | [`research-backed-principles.md`](./prompt-engineering/references/research-backed-principles.md) |
| Prompt quality checklist | [`prompt-quality-checklist.md`](./prompt-engineering/references/prompt-quality-checklist.md) |
| Evals and iteration | [`evals-and-iteration.md`](./prompt-engineering/references/evals-and-iteration.md) |
| RAG/wiki/vector/cache prompts | [`rag-wiki-benchmark-prompts.md`](./prompt-engineering/references/rag-wiki-benchmark-prompts.md) |
| Source-driven prompt audits | [`source-driven-prompt-audit.md`](./prompt-engineering/references/source-driven-prompt-audit.md) |
| Token-efficient style | [`token-efficient-caveman-style.md`](./prompt-engineering/references/token-efficient-caveman-style.md) |

`prompt-engineering/scripts/prompt_lint.py` scans regular `.md`, `.txt`, and `.prompt` files inside a selected directory, skipping file symlinks and targets outside that directory. Explicit file arguments may follow symlinks. Directory scans assume a stable tree; they do not isolate reads from concurrent changes to a shared writable tree. Text diagnostics quote paths and excerpts and escape terminal controls; JSON preserves the source data.

Automatic mode selection and instruction checks skip examples inside top-level backtick and tilde fences. Put the actual instructions outside the fence. A fenced example that says “inspect the repository” cannot satisfy the discovery check. Fenced text still counts toward the total word count.

If a file is missing, unreadable, or invalid UTF-8, the linter still prints results for readable files. It reports input errors on stderr and exits with code 2, even with `--fail-on never`. With `--format json`, stdout stays empty if no file could be read.

Generate a new JSON eval manifest without overwriting existing work:

```bash
python prompt-engineering/scripts/make_prompt_eval.py --type coding --out prompt-eval.json
```

## Repository structure

```text
.
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── pyproject.toml
└── prompt-engineering/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── scripts/
    │   ├── make_prompt_eval.py
    │   ├── prompt_cli.py
    │   ├── prompt_lint.py
    │   └── test_prompt_tools.py
    └── references/
        ├── best-prompt-blueprint.md
        ├── universal-prompt-framework.md
        ├── coding-agent-prompts.md
        ├── instruction-audit.md
        ├── runtime-calibration.md
        ├── task-contract-examples.md
        ├── video-xfhbepnyiks-audit.md
        ├── research-backed-principles.md
        └── ...
```

## Skill design

`prompt-engineering/SKILL.md` is the entrypoint. It controls when the skill triggers, how it routes tasks, and which reference file to load.

The reference files are deliberately split by use case so the agent loads only the relevant guidance. This keeps the skill useful without turning every prompt into a giant instruction dump.

## Contributing

Contributions should improve practical prompt behavior. Avoid generic "best practices" unless they become concrete rules, examples, templates, or checks.

See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](./LICENSE).
