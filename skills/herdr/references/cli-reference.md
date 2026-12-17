# Herdr CLI

仅在 `HERDR_ENV=1` 使用。示例中的 ID 需按 `herdr workspace list` 和 `herdr pane list` 的当前结果替换。操作前核对目标，关闭须明确授权。

## 工作区和标签页

```bash
herdr workspace create --cwd /path/to/project
herdr workspace create --cwd /path/to/project --label "api server"
herdr workspace create --no-focus
herdr workspace focus 2
herdr workspace rename 1 "api server"
herdr workspace close 2
herdr pane close 1-3
```

```bash
herdr tab list --workspace 1
herdr tab create --workspace 1
herdr tab create --workspace 1 --label "logs"
herdr tab rename 1:2 "logs"
herdr tab focus 1:2
herdr tab close 1:2
```

## 窗格

```bash
NEW_PANE=$(herdr pane split 1-2 --direction right --no-focus | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["pane"]["pane_id"])')
herdr pane run "$NEW_PANE" "npm run dev"
herdr pane split 1-2 --direction down --no-focus
```

```bash
herdr pane read 1-1 --source recent --lines 50
```

```bash
herdr pane send-text 1-1 "hello"  # 只填文字
herdr pane send-keys 1-1 Enter  # 单独按键
herdr pane run 1-1 "echo hello"  # 文字加 Enter
```

```bash
herdr pane wait-output 1-3 --match "ready on port 3000" --timeout 30000
herdr pane wait-output 1-3 --match "server.*ready" --regex --timeout 30000
herdr agent wait 1-1 --until done --timeout 60000
```

- `pane read` 默认纯文本，`--ansi` 或 `--format ansi` 保留 ANSI。`visible` 看视口，`recent` 看回滚区，`recent-unwrapped` 合并软换行。
- `pane wait-output` 在合并软换行的内容中匹配，超时退出码 1。`agent wait` 区分 `done`（完成未读）和 `idle`。
- 创建工作区读 `result.workspace`、`result.tab`、`result.root_pane`，创建标签读后两项，拆分读 `result.pane.pane_id`。`--no-focus` 保持当前焦点。发送操作成功无输出，需回读。

[Socket API](https://herdr.dev/docs/socket-api/)
