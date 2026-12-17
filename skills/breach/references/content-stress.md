# 页面内容压力检查

按可变字段选例，可参考[边界样本](../../break-ui/CATALOG.md)。保留真实内容作对照，优先检查长标题、连续路径、中英混排、可选字段缺失、零值与空值、列表数量和失效图片。已知上限用实际约束，推测值标为示例。

1. 记录交付文件 SHA-256。独立 HTML 在临时副本中只替换内容。动态页面用隔离的 fixture、props 或 mock API，不写线上数据。
2. 用相同结构和样式复测目标宽度、缩放与关键操作。记录输入、复现条件、截图、实际影响和未测部分。区分测试脚本完成与页面通过。
3. 清理临时副本并复核原文件 hash，包括失败时。发现变化先核对 diff，保留并发修改。获准修复后用真实数据和失败样本复测。测试数据和开关留在交付物之外。

## 来源

改编自 Emil Kowalski 的 [break-ui](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/break-ui/SKILL.md) 和 [catalog](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/break-ui/CATALOG.md)。
