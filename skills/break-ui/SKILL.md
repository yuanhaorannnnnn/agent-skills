---
name: break-ui
description: |
  用真实业务边界检验 UI 在长文本、缺失字段、数量变化和本地化条件下的可用性。
---

# 界面数据压力测试

1. 查实际字段约束、容器宽度和正常样本。按 [CATALOG.md](CATALOG.md) 选取可信边界，未知上限标明推测。
2. 在测试环境通过 fixture、props、mock 或请求拦截注入脱敏数据。混合长短值、重名、缺图和可空字段，按需覆盖空集、加载、失败、数量跨位、翻译与 RTL。保留正常数据对照。
3. 在真实容器和目标宽度下完成同一操作，检查裁字、遮挡、换行、数字、滚动和焦点。[触屏场景](../cover/references/mobile-interaction.md)另查手势。结合成品判断溢出是否影响使用。

只读审查不改应用或生产数据，不直接改 DOM 制造问题。给出复现值、宽度、受阻操作、根因和取舍。获准修复时保留关键信息，使用边界与正常数据复测。测试入口仅供开发环境使用。

改编自 [Emil Kowalski / break-ui](https://github.com/emilkowalski/skills/tree/8660acef2380863cd8a6f40febd208e4f396d0d2/skills/break-ui) · [MIT](LICENSE)
