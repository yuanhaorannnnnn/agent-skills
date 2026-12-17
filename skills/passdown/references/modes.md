# 会话来源与归档

默认从当前工作区自动识别来源。指定多个 runtime 用逗号分隔，多个工作区可重复传 `--dir`。`--max-tokens` 默认 8000。

```bash
python3 <skill-dir>/scripts/extract_handoff.py --former claude,codex --dir /project/a --dir /project/b --focus "<主题>" --json
```

带审阅交接时，回看相关原文、代码、日志和产物，说明实测结果与未验证推断。跨目录用绝对路径引用原工作区的成果。

## 换新会话

需要清空旧上下文时，在同一工作区开新会话后调用 `/passdown --former codex --focus "<主题>"`。`resume`、`fork` 和 `/compact` 都会保留部分原会话状态。

## 同 runtime 归档

只在用户或既有策略授权清理、且以下条件都满足时归档：

- 新旧会话属于同一 runtime，新会话已完成首条有效、非空的交接答复，无 `systemError` 或 `needs-attention`。
- 源会话空闲，既非当前会话，也未注册为 Herdr agent。
- runtime 提供可逆归档操作。Codex 使用 app-server 的 `thread/archive` 或已提供的 `set_thread_archived`。

保留源 ID 和归档结果。接手失败时恢复本次归档的源会话。条件不足则保持原状，注明原因。扫描去重由 `session_handoff_scan.py` 管理，勿修改或移动原始会话文件。
