---
name: breach
description: |
  HTML presentation for standalone reports, status pages, diagrams (including code-flow / 代码逻辑图 / 代码改动前后对照图) and slide-like pages, with dedicated structured discussion-digest and archive modes. Use for those HTML artifacts, an explicit structured discussion digest, `$breach --archive`, or rendering a registered dossier package. A generic design request, a complete website or application, a bare cognitive map, ordinary reading or text summary does not by itself invoke Breach. Respect the requested medium; content workflows retain ownership. Not for native docs, decks, sheets or rendered video files.
---

## Output Boundary

Breach is the general HTML presentation layer. Designs, test reports, and discussions can all use
HTML. The caller owns the task's content contract and facts.

The dedicated Discussion digest mode additionally organizes an explicitly
requested structured digest using its bundled schema, then renders deterministic
HTML.

## Core Rule

Deliver efficiently while preserving the chosen art direction. A generic page
that erases the requested style is incomplete even if it renders correctly.

Choose one mode:

- **General page** — resolve the artifact direction and inherited constraints, then use website and layout references only where needed under the shared collaboration rules; load the interaction reference for controls or requested motion.
- **Discussion digest** — use the bundled schema and renderer; resolve an artistic direction and use an artifact-specific template when appropriate.
- **Archive (`--archive`)** — render only a registered, dossier-gate-validated standard package with the bundled archive renderer/template and its reference-backed `assets/archive-DESIGN.md`. Material acquisition and conclusions remain upstream; no automatic dossier creation.

## Minimal entry

Choose one artifact mode and read only its route:

- `$breach --archive [manifest.json]` or render an existing dossier material package →
  [Archive](references/archive-mode.md). Require the dossier manifest and its identity catalog; the renderer runs dossier gate before rendering. “调取XX的档案” first belongs to dossier for read-only lookup; dossier then calls Archive by default with the registered manifest, Breach does not perform the lookup or modify the source dossier.
- Code execution diagrams or before/after code walkthroughs (e.g. “把这段代码的处理逻辑画出来”, “画一下优化前后谁在等”) → [General page](references/general-page.md) with [code-flow](references/code-flow.md);
- HTML status page, diagram, slide-like page, PR/incident page →
  [General page](references/general-page.md) ;
- Multi-party email, issue, PR, chat, or forum discussion digest →
  [Discussion digest](references/discussion-digest-mode.md) ;

## Output Location

HTML artifacts write to the **current repo working directory**, NOT to the
source material directory. Default output paths by context:

- Defect fix plans → `.proposal/repair/<bug-id>/index.html`
- Design proposals → `.proposal/<topic>/index.html`
- Research findings → `.research/<topic>/index.html`
- Archive → `.proposal/archive/<dossier-id>/index.html`, outside the read-only source package.
- General artifacts → caller-specified path, defaulting to `.proposal/` if unspecified

When invoked by another skill (e.g., repair), the caller provides the output
path; breach accepts it and writes there. Never write HTML into
`/media/$USER/2T/yunxiao/` or other Phase 0 scraped data directories.

## Canon 输出边界

读取共享契约：`~/.agents/references/canon-output-contract.md`。

- HTML 页面是 artifact，仍写在调用者指定的 `.proposal/`、`.research/`、`queries/` 或其他 repo-local 路径。
- Discussion digest 的 JSON 是可审计中间产物；决议、争议和 action items 可提升到 Canon `decisions/`、`tasks/`、`patterns/` 或 update-card。
- breach 不主动复制 HTML 到 Canon；Canon 默认只记录 absolute path、HTTP URL、页面类型和它支持的 task/decision/incident。
- 长期结论由调用方或本流程在目标页记一次，待摄入时才另建 update card。
