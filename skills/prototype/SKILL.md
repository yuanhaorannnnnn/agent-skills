---
name: prototype
description: |
  为同一 UI 任务做可切换、可操作的原型，比较布局、密度、交互或动效。单一实现、风格讨论和非 UI 技术验证不触发。
---

# 交互原型对照

先确定要做的选择。自主视觉设计按[跨媒介规范](../../references/cross-media-design.md)处理。

1. 通常做两到三个方案，按用户能感知的差异命名。固定内容、数据、初始状态和设备条件。
2. 在独立目录或开发页复用项目组件和 tokens，跑通关键操作。注明模拟内容与未接入功能，隔离真实写入和生产构建。
3. 参照 [PICKER.md](PICKER.md)，同一视口一次看一个全尺寸方案。支持直达链接、键盘和触控。切换时清理计时器、在途响应和焦点，动态数据安全渲染。
4. 本地 HTML 仅用 `127.0.0.1` 临时服务目标目录，验证后停止。逐个检查切换、刷新、主任务和控制台。按需读[移动交互](../cover/references/mobile-interaction.md)。

交付对照入口、操作方法、收益与代价、推荐和[验证范围](../cover/references/delivery-evidence.md)。用户选定并授权实施后，才将选中方案迁入正式实现并复验。

改编自 [Emil Kowalski / prototype](https://github.com/emilkowalski/skills/tree/8660acef2380863cd8a6f40febd208e4f396d0d2/skills/prototype) · [MIT](LICENSE)
