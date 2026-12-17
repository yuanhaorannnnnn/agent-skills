---
name: x-likes-digest
description: |
  读取本人 X/Twitter 新增 Likes，按当周内容制作娱乐 HTML 周报，按授权发到 Gmail。触发于“处理本周 X 点赞”“X likes 周报”“把最近点赞发我邮箱”。不写 Wiki，不修改 X 状态。
---

# X 瞎看

只读本人身份和 `liked_tweets`。账号 `haoran_yuan`，OAuth 由 `~/.local/bin/xurl --app x-bookmark-ingest` 管理，不输出凭据。X 读取含探测都先按[付费保护](../../references/paid-usage-policy.md)核算上限和预留预算。认证、授权、额度或预算失败直接停止，不切换渠道绕过。

## 增量

命令入口 `python3 <skill-dir>/scripts/x_likes_digest.py`。状态目录 `~/.codex/automations/x-likes/`，保留 `state.json`、`issues/<issue-id>/` 和 `memory.md`。

1. 先 `status`。有 `pending.json` 就恢复冻结的 HTML，仅处理未发送部分，不重新 build。
2. 无 `baseline_at` 时只建基线，不发信。优先 `import-archive --path <like.js>`，没有归档则报告受阻。用户明确同意 API 基线后最多 `baseline --recent 100 --max-pages 1`。
3. 有基线先 `probe`，成功后 `build`。从最新读到 `seen` 边界。用户指定本期起点时用 `set-start --tweet-id <id> --manifest <pending.json>`，含该帖及更新项。
4. 总时限 45 分钟，单请求 45 秒。只在 CLI 缺失、不可执行或瞬时传输故障时，按预算串行尝试一次下述备用方式。401、403、402 或 OAuth 失败不重试。

## MCP 备用

用 `xapi_wiki` 或同账号 `xapi` 的 `get_users_me` 和 `get_users_liked_posts`，字段对照脚本 `POST_FIELDS/EXPANSIONS/MEDIA_FIELDS/USER_FIELDS`，MCP 用 `post.fields`。每页最多 100 条，按预算上限取至已见 ID 或末页，仍有 `next_token` 且未到边界时报告 partial 并停止。无法设置单请求超时时说明。

当轮结果写 `<state-dir>/mcp-likes.json`，保留 `user.id/username`、顺序 `data`、去重的 `includes.users/media/tweets` 和末页 `meta`。依次运行 `probe`、`build`，两者都加 `--mcp-source <snapshot>`。不复用旧快照，`--source-json` 仅离线演示。

## 周报与投递

沿用 `build_html` 的 [It’s Nice That](https://www.itsnicethat.com/) 刊头与分组风格。按实际图片、视频、文字、长文和外链分组，不筛选、不点评。每帖最多两图，视频只附时长和原帖链接，长文最多 160 字。敏感、成人或明显冒犯条目只给警告和原帖链接，不复述或展示媒体。

按[邮件运行约定](../../references/automation-runtime.md)仅发 Gmail `me`，不抄送或转发。主题 `X 瞎看 · YYYY.MM.DD`，每封不超过 60 条和 95 KB，多封加 `(1/2)` 等序号。

- 发前运行 `validate-pending --manifest <pending.json>`，失败保留 pending 并停止。
- 逐 part 以 UTF-8 HTML 发送，取得 Gmail message ID 后执行 `mark-sent --issue <issue-id> --part <n> --gmail-id <id>`。
- 核对 `last_success_at` 和已发 ID，报告 `discovered`、`sent`、`parts`、`gmail_ids`、`remaining` 及本地 HTML 绝对路径。
