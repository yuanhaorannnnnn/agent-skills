# 讨论摘要 JSON

```json
{
  "title": "讨论标题",
  "source_id": "Issue #42",
  "source_url": "https://example.org/discussion/42",
  "participant_count": 1,
  "message_count": 1,
  "date_range": "2026-06-01",
  "tldr": "1-2 句话核心结论",

  "participants": [
    {
      "name": "显示名",
      "role": "OP",
      "initial_stance": "初始立场（可简短）",
      "final_stance": "最终立场或 changed/unchanged",
      "representative_quote": "一句最能代表其立场的发言（原文）",
      "rationale": "为何持此立场"
    }
  ],

  "timeline": [
    {
      "date": "2026-06-01",
      "author": "显示名",
      "text": "发言内容摘要",
      "is_key": true,
      "why_key": "Pivotal question / New evidence / Framework shift / Participant change"
    }
  ],

  "decisions": [
    {
      "status": "decided",
      "summary": "决议内容",
      "detail": "详细说明",
      "icon": "✅"
    }
  ],

  "unresolved": [
    "未解决的问题 1",
    "未解决的问题 2"
  ],

  "action_items": [
    "待办 1 @负责人",
    "待办 2"
  ]
}
```

## 字段约束

- `participants[].role` 取 `OP / Core / Reviewer / Commenter / Observer`。`decisions[].status` 取 `decided / leaning / stalled`，可省略 `icon` 使用渲染器默认值。
- `timeline` 最多 30 条，`is_key` 条目 ≤ 8 个
- `decisions` 至少 1 条（没有决策也要写"无明确结论"）
- `unresolved` 不能空——没有就是 `["无"]`
- 所有 `name`/`author` 使用原始显示名，不翻译
