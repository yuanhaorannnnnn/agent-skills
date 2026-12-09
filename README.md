# agent-skills

**Contract-tested workflows and skills for coding agents — install once, run in Codex and Claude Code.**

[![CI](https://github.com/yuanhaorannnnnn/agent-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/yuanhaorannnnnn/agent-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Node >= 18](https://img.shields.io/badge/node-%3E%3D18-brightgreen.svg)](package.json)
[![skills.sh](https://skills.sh/b/yuanhaorannnnnn/agent-skills)](https://skills.sh/yuanhaorannnnnn/agent-skills)

English | [简体中文](README.zh-CN.md) · [Install](#install) · [Workflow](#workflow) · [Skill Catalog](#skill-catalog) · [Verification](#verification)

> [!NOTE]
> Not a prompt dump. Every skill declares its trigger boundary, verification gate, and artifacts in `manifest.yaml`; `node scripts/install.mjs doctor` fails whenever the manifest, skill directories, and installed symlinks disagree.

---

## Highlights

- **Single declarative registry (`manifest.yaml`)** — maps one-to-one onto `skills/*/SKILL.md` with explicit `enabled`, `category`, `invocation`, `role`, `calls`, and `handoffs` graphs (`calls` stay restricted to model-invoked skills; `handoffs` remain independent user-invoked transfers).
- **Agent-neutral symlink installer** — links enabled skills plus `.scripts` into `~/.agents/skills/` without overwriting links owned by other sources, and prunes retired `~/.claude/skills/` links created by older installs.
- **Gates before irreversible actions** — debugging (`neutralize`), alignment (`traceback`), closeout (`sanitize`), and design (`cover` / `breach`) encode reproduction, evidence, and confirmation explicitly.
- **CI-enforced contracts** — pushes and pull requests run `doctor` plus three contract and unit test suites.

---

## Workflow

```text
INTAKE           STUDY            EXECUTE          VERIFY           SHIP
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│ passdown   │ → │ chart      │ → │ execute    │ → │ traceback  │ → │ sanitize   │
│ handoff    │   │ study hub  │   │ run task   │   │ align gate │   │ close out  │
└────────────┘   └────────────┘   └────────────┘   └────────────┘   └────────────┘

Defect loop:   neutralize (root cause) → repair (bug ticket) → traceback (regression alignment)
Learning loop: codify (guardrail) · after-action (post-mortem)
```

Example CI-failure flow: start with `neutralize` to record reproduction and root-cause evidence, run `traceback` to verify plan/code/test alignment, then close out with `sanitize`. Domain skills also trigger from their own boundaries (e.g., `conops` for technical design docs, `after-action` for incident write-ups).

---

## Install

### Standard `skills` CLI (fastest, no clone)

```bash
npx skills add yuanhaorannnnnn/agent-skills --list                    # preview catalog
npx skills add yuanhaorannnnnn/agent-skills -s neutralize -a codex    # install one skill
npx skills add yuanhaorannnnnn/agent-skills                           # install all
```

<details>
<summary><strong>Clone and install locally (Node.js 18+, enables local <code>doctor</code> and tests)</strong></summary>

```bash
git clone https://github.com/yuanhaorannnnnn/agent-skills.git ~/.agents/repos/agent-skills
cd ~/.agents/repos/agent-skills
npm ci
node scripts/install.mjs install
node scripts/install.mjs doctor
```

Update later:

```bash
node scripts/install.mjs update    # git pull --ff-only, then reinstall
```

</details>

---

## Skill Catalog

| Domain | Skills |
|---|---|
| **Workflow & Delivery** | `passdown` · `execute` · `sanitize` · `joint-ops` · `warroom` · `dossier` · `tasking` · `repair` |
| **Debug, Review & Learning** | `neutralize` · `traceback` · `debrief` · `chart` · `codify` · `after-action` · `go-nogo` |
| **Design & Writing** | `conops` · `paperwork` · `cover` · `breach` · `cartographic-recon` |
| **Media, Browser & Automation** | `acquisition` · `wechat-capture` · `agent-browser` · `herdr` · `x-likes-digest` |

<details>
<summary><strong>Full registry table (25 entries synced with <code>manifest.yaml</code>)</strong></summary>

| Skill | Category | Invocation | Role | What it does |
|---|---|---|---|---|
| `acquisition` | media | user | adapter | Ingest videos, articles and PDFs into a knowledge base |
| `agent-browser` | browser | user | adapter | Drive and verify web tasks in an isolated Chrome session |
| `after-action` | workflow | model | renderer | Write a post-mortem for a hard fix |
| `breach` | design | model | renderer | Single-page HTML deliverables; discussion digest and read-only dossier archive modes |
| `chart` | learning | user | orchestrator | Build a durable Study Hub for a repo or product |
| `codify` | workflow | model | discipline | Distill one reusable guardrail from a mistake |
| `conops` | workflow | model | renderer | Technical design document for review |
| `cover` | design | user | renderer | Create a cross-media DESIGN.md art direction and token spec |
| `cartographic-recon` | design | user | orchestrator | Create and revise illustrated maps with geographic evidence and visual checks |
| `debrief` | review | model | renderer | Explain completed work, code changes and verification evidence |
| `dossier` | workflow | user | orchestrator | Three modes: create, retrieve, update; person creation and “查这个人” use the OSINT branch from links, IDs or names; retrieval keeps source dossiers read-only and defaults to a separate Breach Archive HTML |
| `execute` | workflow | model | orchestrator | Run a task and leave a resumable record |
| `go-nogo` | meta | model | discipline | Decide whether a new skill or tool is worth building |
| `herdr` | automation | model | adapter | Inspect and drive Herdr panes |
| `neutralize` | debugging | model | discipline | Root-cause a defect, then scan for the same pattern nearby |
| `paperwork` | writing | model | discipline | Draft or rewrite technical documents around reader task and evidence |
| `passdown` | workflow | user | adapter | Hand off context from another agent session |
| `repair` | workflow | user | orchestrator | Four-stage bug-ticket workflow (Yunxiao) |
| `sanitize` | workflow | user | orchestrator | Close out a task with commits, or write a full technical report |
| `tasking` | workflow | user | orchestrator | Four-stage requirement workflow (Yunxiao) |
| `traceback` | review | model | discipline | Design → implementation → tests alignment gate |
| `joint-ops` | workflow | user | orchestrator | Coordinate product development teams and delivery |
| `wechat-capture` | media | user | adapter | Capture public WeChat articles outside Wiki ingestion |
| `warroom` | workflow | user | orchestrator | War Room: multi-model route review; `--joint` invites external providers or agents (local DSH adapter) |
| `x-likes-digest` | automation | user | adapter | Weekly digest of liked posts on X |

Adding, removing, or disabling a skill means editing `manifest.yaml` first, updating this table, and running the verification suite below.

</details>

---

## Verification

```bash
node scripts/install.mjs list       # list enabled skills by category
node scripts/install.mjs doctor     # check manifest, skill dirs and installed links

python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m unittest discover -s skills/acquisition/tests -p 'test_*.py'
python3 -m unittest discover -s skills/passdown/tests -p 'test_*.py'
```

[GitHub Actions](https://github.com/yuanhaorannnnnn/agent-skills/actions/workflows/ci.yml) runs the same checks on every push and pull request.

<details>
<summary><strong>Repository layout</strong></summary>

```text
skills/<skill-name>/
├── SKILL.md            # skill definition and trigger boundary
├── references/         # reference contracts (optional)
├── scripts/            # gates and helper scripts (optional)
├── evals/              # trigger evals (optional)
└── templates/          # output templates (optional)
scripts/
├── install.mjs         # install, update, list, doctor
└── skill_telemetry.py  # privacy-safe local outcome events
manifest.yaml           # skill registry
tests/                  # repository contract and install tests
```

</details>

## Boundaries, Contributing & License

- **Maturity**: Iterating quickly with no stable release; skill names, contracts, and install scope can change, with no externally verified adoption or compatibility promise yet.
- **Language**: Skill bodies are currently written in Chinese (matching active use); `description` frontmatter and this README serve as the English entrypoint.
- **Contributing & Security**: Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing a skill or workflow; report security issues privately through [SECURITY.md](SECURITY.md).
- **License**: [MIT](LICENSE)
