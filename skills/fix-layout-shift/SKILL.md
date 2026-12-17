---
name: fix-layout-shift
description: |
  定位加载或交互后的布局跳动、按钮位移和 CLS 问题。按授权测量或修复。
---

# 布局偏移

限定路由、关键操作和目标宽度。使用本地测试数据，保留现有依赖和登录边界。

1. 新浏览器上下文禁缓存，记录网络与 CPU 条件。导航前用 `addInitScript` 注入 [observe.js](scripts/observe.js)，从导航开始录像。
2. 等待字体、图片和数据稳定，设超时。用 `window.__uiShiftProbe.snapshot()` 取首屏结果。交互前调用 `window.__uiShiftProbe.startFlow()`，结束后再取快照。完整导航前先保存。
3. 对照录像、时间与前后矩形，沿受影响元素向上查[触发原因](CATALOG.md)。分别检查首屏和交互，包含输入后 500 ms 内的偏移。transform、跨域帧等盲区人工复核，无 API 时标为不可测。
4. 获准修复时按真实尺寸预留空间，用原数据、节流、宽度与操作复测。

报告移动对象、原因、前后变化和录像覆盖范围。窗口分值只代表本次观测。

改编自 [Emil Kowalski / fix-layout-shift](https://github.com/emilkowalski/skills/tree/8660acef2380863cd8a6f40febd208e4f396d0d2/skills/fix-layout-shift) · [MIT](LICENSE)
