# 布局偏移排查

从录像和 `observe.js` 对齐时间。报告指出移动的元素，沿其上方、相邻元素和父容器查哪一项先改变了尺寸。

| 现象 | 查什么 | 常用处理 |
|---|---|---|
| 首屏整段换行 | Web 字体替换、字重、图标字体 | 对齐 fallback 度量，预载首屏关键字重，图标 SVG 明确宽高 |
| 图片到达后下推 | 缺比例、响应式裁切、视频封面 | 用真实宽高或 `aspect-ratio`，在相同槽位替换占位图 |
| 请求完成后跳动 | 延迟插入、异步组件、权限或计数 | 在最终位置预留空间，加载和失败态沿用同一容器 |
| 骨架屏替换时增长 | 骨架按字号估高，遗漏行高、gap、边框 | 对齐真实行盒、行数和内外间距 |
| 数字、选中项或按钮抖动 | 比例数字、粗体变宽、加载标签改变 | `tabular-nums`、按最大位数留宽，叠放标签或预留粗体宽度 |
| 点击后一段时间才移动 | 异步结果或提示进入文档流 | 点击时就给最终尺寸的反馈，核对弹出、关闭和焦点恢复 |
| 弹窗出现时页面横移 | 滚动条消失、`100vw` 含滚动条宽 | 容器用 `width:100%`，按需 `scrollbar-gutter:stable` |
| 手机地址栏或键盘挤压 | 视口单位、重复安全区补偿 | 分辨需要稳定高度的 `svh` 和跟随变化的 `dvh`，实测键盘与旋转 |
| hydration 后替换内容 | 服务端与客户端的登录态、时区、语言、主题或初始宽度不一致 | 统一首帧输入，未知状态按最终占位 |
| 滚动中跳到别处 | 列表前插、虚拟行估高、历史滚动恢复 | 记录可见锚点，复测数据返回前后的位置 |
| 嵌入内容晚到 | 外部组件、广告或 iframe 改高 | 约定容器尺寸，跨域内部变化看录像 |
| 动画牵动邻居 | 每帧改变流内尺寸或吸顶栏高度 | 只需视觉位移时用 transform 和 opacity，保留有意的布局展开 |

## CSS 示例

字体替代值按真实字体文件生成。示例数值仅示意。

```css
@font-face {
  font-family: "Inter Fallback";
  src: local("Arial");
  size-adjust: 107%;      /* generated values; don't guess them */
  ascent-override: 90%;
  descent-override: 22%;
  line-gap-override: 0%;
}

body {
  font-family: Inter, "Inter Fallback", system-ui, sans-serif;
}
```

按钮以最宽标签占位。隐藏的标签同时退出交互。

```css
.button-labels {
  display: inline-grid;
}

.button-labels > * {
  grid-area: 1 / 1;
}

.button-labels > [data-hidden] {
  visibility: hidden;
}
```

导航项预留选中后的字重宽度。`data-text` 与当前标签保持一致。

```css
.tab::after {
  content: attr(data-text);
  font-weight: 600;
  visibility: hidden;
  display: block;
  height: 0;
  overflow: hidden;
}
```

## 测量范围

Layout Instability API 可能漏掉 transform、跨域帧内部、视口外的变化，以及只改变自身大小而未推开其他内容的元素。结合录像检查原位文字抖动和输入后的移动。

来源见[主文件](SKILL.md)与 [MIT 许可](LICENSE)。
