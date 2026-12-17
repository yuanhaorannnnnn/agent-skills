---
name: interrupt-ui
description: |
  检查 UI 动画在快速连点、反向操作和中途取消时的跳变、吞点击和焦点丢失。按授权修复。
---

# 动画中断

只用无副作用的测试数据，禁止连击真实提交、付款或删除操作。

1. 查状态所有者、焦点、遮罩、滚动锁和结束回调，分清动画锁与业务禁用。
2. 在真实浏览器中，分别在动画约 30% 和 70% 处反向，或一秒切换五次。按需测 Escape、拖动接管、切页与模态背景。
3. 用 `requestAnimationFrame` 采样运动属性，对照正常轨迹。等旧回调到期，核对最后一次有效输入、焦点、遮罩和滚动锁。
4. 仅获准后修复。优先用组件原生机制从当前显示值继续过渡，保留拖动速度和防重复提交。检查过期回调和节点重建。
5. 按原序列复测正常、reduced-motion 和零时长。交付最短复现、预期、实际和未测项，静态推断单列。

改编自 [Emil Kowalski / interrupt-ui](https://github.com/emilkowalski/skills/tree/8660acef2380863cd8a6f40febd208e4f396d0d2/skills/interrupt-ui) · [MIT](LICENSE)
