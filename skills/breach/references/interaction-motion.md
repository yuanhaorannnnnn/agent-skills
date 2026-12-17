# 页面交互与动效

优先复用项目控件与动效变量。独立 HTML 可用语义化元素、CSS 和少量 JS。没有既有设定时，按压反馈从 100–160 ms、小范围过渡从 150–240 ms 试起。浮层从触发位置展开。优先动 transform 和 opacity，需要自然换行的内容保留真实高度。

| 控件 | 行为 |
|---|---|
| 按钮与复制 | 键盘焦点和按下反馈可见。剪贴板成功后才提示已复制，失败时保留可选文字，不抢焦点。 |
| 标签页 | 同步选择、可见面板和 ARIA 状态，支持方向键、Home、End 和单一 Tab 停靠点。 |
| 展开项 | 优先 details/summary。收起后隐藏链接退出焦点顺序。 |
| 弹窗 | 标题、初始焦点、焦点约束、Escape、关闭按钮和焦点恢复。按下和松开都在背景上才按背景点击处理。 |

快速反向时从当前显示状态继续，取消过期回调。状态提交独立于 `transitionend`。脚本初始化前保留可读内容。响应运行中的 `prefers-reduced-motion` 变化。

实测键盘、连续点按、中途反向、文字放大和[触屏操作](../../cover/references/mobile-interaction.md)。观察卡顿时再分析渲染开销。把动效来源、版本和本地修改写入页面来源注释。

## 来源

据 Emil Kowalski 的 MIT 许可资料整理。

- [animate](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/animate/SKILL.md)
- [animation-performance](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/animation-performance/SKILL.md)
- [mobile-native](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/mobile-native/SKILL.md)
