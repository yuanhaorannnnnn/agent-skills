# 联合会商

`--joint` 由主 agent 组织。模型 API 只对指定输入推理，独立 Harness 可在约定权限下使用自己的工具。内置 adapter 是本机 DSH Web Host，其他服务按实际可用连接接入。

核对参与者身份、材料范围与权限。可能计费时先按[付费保护](../../../references/paid-usage-policy.md)预留预算。仅交付授权的脱敏快照，保留版本、来源、hash 和缺口。首轮给相同事实，不附其他人的判断。外部意见回到[主流程](../SKILL.md)交叉质疑。接入不完整时如实说明实际参与范围。

## DSH 材料包

`packet.json` 放在本次临时目录。只列获准的 UTF-8 文本副本，路径相对清单且不能越界或经过 symlink。清单和正文合计、最终提示词各限 128 KiB。图片、PDF 先转成可追溯的获准摘录，不发送凭据。

```json
{
  "version": "review-snapshot-v1",
  "question": "哪项前提发生变化会推翻当前选择？",
  "background": "S1：本轮讨论中的待验证假设。",
  "files": []
}
```

`version`、`question`、`files` 必填，仅内联文字时 `files` 为空数组。附文件时每项填 `{"path":"materials/brief.md","sha256":"<文件的 64 位小写十六进制摘要>"}`。`background` 用于内联文字。只有引用既有卷宗时才附 `dossier_id`。会商不自动建档或更新卷宗。

## DSH Web Host

War Room 通过已安装的 Codex DSH 插件使用同一个本机 Web Host。War Room 负责材料快照和会商，插件负责新建会话、投递、查收、追问和取消。评审只新开独立会话。

```bash
python3 <skill-dir>/scripts/dsh_agent.py inspect
python3 <skill-dir>/scripts/dsh_agent.py start \
  --packet /absolute/export/packet.json \
  --job /absolute/scratch/new-review/job.json \
  --provider <catalog-provider-id> --model <catalog-model-id> --effort <supported-effort>
python3 <skill-dir>/scripts/dsh_agent.py status --job /absolute/scratch/new-review/job.json
python3 <skill-dir>/scripts/dsh_agent.py result --job /absolute/scratch/new-review/job.json
python3 <skill-dir>/scripts/dsh_agent.py follow-up \
  --job /absolute/scratch/new-review/job.json --brief /absolute/follow-up.txt
python3 <skill-dir>/scripts/dsh_agent.py cancel --job /absolute/scratch/new-review/job.json
```

- `inspect` 核对实际 provider、model 和 effort。客户端可用 `CODEX_DSH_CLIENT` 或子命令前的 `--client <path>` 指定，默认取本机插件缓存最新正式版。
- `start` 用尚不存在的 job 父目录，核对独立空工作区、`minimal` 和 `read-only`。两项 preset 仍允许部分工具访问，不能承诺网络或数据隔离。
- 超时用同一 job 查状态。追问对应新的 request ID，取消后核实最终状态。等待审批时交回主 agent。
- 收到 `completed` 时核对实际模型、权限、请求归属、事件和完整回复。出现额外工具调用、跨材料混入或回复缺失时标明缺口。连接成功只能证明预检。
