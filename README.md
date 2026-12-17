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
- **Agent-neutral symlink installer** — links shared guidance at `~/.agents/references/` and enabled skills plus `.scripts` in `~/.agents/skills/` without overwriting links owned by other sources, and prunes retired `~/.claude/skills/` links created by older installs.
- **Gates before irreversible actions** — debugging (`neutralize`), alignment (`traceback`), closeout (`sanitize`), and design (`cover` / `breach`) encode reproduction, evidence, and confirmation explicitly.
- **CI-enforced contracts** — pushes and pull requests run `doctor` plus three contract and unit test suites.

---

## Workflow

```text
INTAKE           EXECUTE          VERIFY           SHIP
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│ passdown   │ → │ execute    │ → │ traceback  │ → │ sanitize   │
│ handoff    │   │ run task   │   │ align gate │   │ close out  │
└────────────┘   └────────────┘   └────────────┘   └────────────┘

Defect loop:   neutralize (root cause) → traceback (regression alignment)
Retrospective: debrief (change evidence and incident history)
```

Example CI-failure flow: start with `neutralize` to record reproduction and root-cause evidence, run `traceback` to verify plan/code/test alignment, then close out with `sanitize`. Domain skills also trigger from their own boundaries (e.g., `conops` for technical design docs, `debrief` for incident write-ups).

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

For personal workflows, link existing data directories once. Point each link
at the corresponding repository root. The installer manages `~/.agents/references/`
and leaves these two data links alone. Run `doctor` to check configured roots.

```bash
ln -sT /path/to/Canon ~/.agents/canon
ln -sT /path/to/wiki ~/.agents/wiki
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
| **Workflow & Delivery** | `passdown` · `execute` · `sanitize` · `joint-ops` · `warroom` · `dossier` · `deck` · `recon` *(Archived: `repair`, `tasking`)* |
| **Debug & Review** | `neutralize` · `traceback` · `debrief` |
| **Design & Writing** | `conops` · `paperwork` · `cover` · `breach` · `prototype` · `break-ui` · `interrupt-ui` · `fix-layout-shift` · `cartographic-recon` |
| **Media, Browser & Automation** | `acquisition` · `bilingual` · `video-zh-sub` · `wechat-capture` · `agent-browser` · `herdr` · `x-likes-digest` · `aviation-analyst` · `my-dou` · `netease-mail` |

<details>
<summary><strong>Full registry table (35 entries, 30 enabled, synced with <code>manifest.yaml</code>)</strong></summary>

| Skill | Category | Invocation | Role | What it does |
|---|---|---|---|---|
| `acquisition` | media | user | adapter | Ingest videos, articles and PDFs into a knowledge base |
| `agent-browser` | browser | user | adapter | Drive and verify web tasks in an isolated Chrome session |
| `after-action` | workflow | model | renderer | Archived · incident review moved to `debrief` |
| `aviation-analyst` | media | user | adapter | Aviation analysis |
| `my-dou` | media | model | adapter | Read personal Douban history |
| `netease-mail` | automation | model | adapter | NetEase mailbox operations |
| `bilingual` | media | user | renderer | Build searchable bilingual PDFs for prose, technical reference, transcripts, collections, and rankings |
| `breach` | design | model | renderer | Single-page HTML deliverables; discussion digest and read-only dossier archive modes |
| `codify` | workflow | model | discipline | Archived · see [shared rule criteria](references/mistake-rules.md) |
| `conops` | workflow | model | renderer | Technical design document for review |
| `prototype` | design | model | renderer | Compare interactive UI variants in an isolated switcher |
| `break-ui` | design | model | discipline | Stress-test layouts with realistic boundary data |
| `interrupt-ui` | design | model | discipline | Test animation reversals, rapid input and focus recovery |
| `fix-layout-shift` | design | model | discipline | Measure layout shifts during loading and interaction |
| `cover` | design | user | renderer | Create a cross-media DESIGN.md art direction and token spec |
| `cartographic-recon` | design | user | orchestrator | Create and revise illustrated maps with geographic evidence and visual checks |
| `debrief` | review | model | renderer | Reconstruct changes and incidents from original evidence |
| `deck` | workflow | user | orchestrator | Author slide-deck Markdown outlines before rendering HTML via `breach` or `.pptx` |
| `dossier` | workflow | user | orchestrator | Three modes: create, retrieve, update; person creation and “查这个人” use the OSINT branch from links, IDs or names; retrieval keeps source dossiers read-only and defaults to a separate Breach Archive HTML |
| `execute` | workflow | model | orchestrator | Run a task and leave a resumable record |
| `go-nogo` | meta | model | discipline | Archived · separate personal prompt `&技能评估` |
| `herdr` | automation | model | adapter | Inspect and drive Herdr panes |
| `neutralize` | debugging | model | discipline | Root-cause a defect, then scan for the same pattern nearby |
| `paperwork` | writing | model | discipline | Complex technical writing, source synthesis and evidence review |
| `passdown` | workflow | user | adapter | Hand off context from another agent session |
| `recon` | workflow | model | discipline | Qualify an incoming customer problem and prepare the next two-way discovery conversation |
| `repair` | workflow | user | orchestrator | Archived · Four-stage bug-ticket workflow (Yunxiao) |
| `sanitize` | workflow | user | orchestrator | Close out a task with commits, or write a full technical report |
| `tasking` | workflow | user | orchestrator | Archived · Four-stage requirement workflow (Yunxiao) |
| `traceback` | review | model | discipline | Design → implementation → tests alignment gate |
| `joint-ops` | workflow | user | orchestrator | Coordinate product development teams and delivery |
| `wechat-capture` | media | user | adapter | Capture public WeChat articles outside Wiki ingestion |
| `video-zh-sub` | media | user | renderer | Localize English videos with bilingual ZH/EN subtitles and Chinese replacements for on-screen annotations |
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
└── skill_telemetry.py  # historical counts (read only)
manifest.yaml           # skill registry
tests/                  # repository contract and install tests
```

</details>

## Boundaries, Contributing & License

- **Maturity**: Iterating quickly with no stable release; skill names, contracts, and install scope can change, with no externally verified adoption or compatibility promise yet.
- **Language**: Skill bodies are currently written in Chinese (matching active use); `description` frontmatter and this README serve as the English entrypoint.
- **Contributing & Security**: Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing a skill or workflow; report security issues privately through [SECURITY.md](SECURITY.md).
- **License**: [MIT](LICENSE)
