---
name: joint-ops
description: |
  用户要求用 agent team、联合作战或 joint-ops 推进产品开发时，按需组织调研、原型、实现、独立评审、测试和集成。普通问答和单点修改不触发。
---

# 产品开发联合作战

主 agent 负责产品方向、用户沟通、分工、集成、验收和交付。读项目约定、已有任务和用户指定的实际参考，核对工作区、基线、未提交改动和授权。拿真实样例验证最难成立的假设，决定是否展开。重大方向分歧交用户决定。

## 分工

- 调研与原型优先 `product_research_prototype`，视觉评审与修复优先 `product_visual_review`。角色定义在 `~/.codex/agents/product-research-prototype.toml` 和 `~/.codex/agents/product-visual-review.toml`

## 视觉

先读[跨媒介设计规范](../../references/cross-media-design.md)。默认追求先锋、大胆、有艺术性，形成作品自己的辨识度。

- 实际做视觉设计、界面原型、优化或评审的人按 `~/.agents/repos/impeccable/plugin/skills/impeccable/SKILL.md` 使用 Impeccable，无需全局安装。先核对上下文隔离与委托权限，冲突交主 agent 协调。交回工具版本、所用流程、渲染和未验证项。工具不可用时说明专业替代办法与覆盖差异。
