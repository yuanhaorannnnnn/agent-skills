# 正式技术报告

从 `~/.agents/canon/tasks/<task>.md` 及其引用的提交、测试、日志和交付物还原任务。旧 `.planning/conversations/` 和 `.agent-state/conversations/` 可补充当时背景。关键判断标明可核对的原始依据。

按 `report_gate.py` 能识别的六个英文标题组织 Markdown：

1. **Abstract**　背景、问题、方案和主要结果。
2. **Related Work**　比较过的路线与取舍依据。
3. **Method**　技术选择、约束和代价。
4. **Implementation**　模块分工、实现和数据流。
5. **Evaluation**　对照验收条件列出实测和缺口，区分静态检查、构建、运行和基准测试。
6. **Conclusion and Future Work**　结论、剩余风险和下一步。

默认保存在当前仓库，正文引用 Canon 任务路径、commit 或实际使用的过程记录。按[主文件](../SKILL.md)检查并登记绝对路径。
