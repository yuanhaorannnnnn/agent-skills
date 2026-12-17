---
name: my-dou
description: |
  通过本机 douban CLI 只读查询、统计或导出我的豆瓣电影、图书、音乐、游戏标记及短评、长评、加入的小组和豆列。
metadata:
  requires:
    bins: ["douban"]
  cliHelp: "douban help"
---

# 我的豆瓣

先用 `douban auth --status` 检查登录。首次或失效时由用户在本机复制 Cookie 并执行 `xclip -selection clipboard -o | douban auth`。需要 `bid`、`ck` 和 `dbcl2`，保存在 `~/.config/douban-cli/cookie`（0600）。不索取密码，不在聊天或日志展示凭据。

`frodo.douban.com/api/v2/~me` 可能在登录有效时返回 403。CLI 从 `dbcl2` 解析 uid，用 `people/<uid>/doulists/all` 验证。

## 常用查询

```bash
douban whoami
douban marks --type movie --status done --limit 20
douban marks --type movie --status done --all --json
douban reviews --type movie --limit 20
douban groups
douban doulists
```

- 类型用 `movie / book / music / game`，状态用 `done / doing / wish`。他人公开记录加 `--user <uid>`。短评在 marks，reviews 只含长评。
- 开放问题先看最近 20 条。统计用 `--all --json` 后在本地聚合，引用影片带豆瓣 ID 和链接。全量串行，连续失败或限流时停止。
- 小组和豆列依赖登录态与网页结构，异常时核对 `group/people/<uid>/joins` 和 `people/<uid>/doulists/all`。

数据仅在本机处理，不修改标记、评分、评论或豆列。
