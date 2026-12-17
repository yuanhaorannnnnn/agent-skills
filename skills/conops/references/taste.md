# 方案表达对照

以下为写法示例，项目事实和数值以当次材料为准。

| 原句 | 可以写成 |
|---|---|
| 本方案具有较高的可扩展性 | 补 IR 和 Gray 时，在 `output_components` 增加枚举值即可，沿用同一个 ToF actor。 |
| 深度还原沿用 RGB-D 的实现 | 深度还原调用 `DepthImageEncoding::ConvertEncodedDepthToUint16Millimeters()`。 |
| 点云输出格式为固定大小的浮点数组 | 每点含 x、y、z、i 四个 float32。默认每帧 `240 × 156 × 16 = 599040` bytes。 |
| 建议产品侧明确业务定义 | 第一版交付可用的 ToF 点云数据流，还是需要完整物理仿真？后者需要另估范围。 |
| 需要加强测试 | 分别核对 Blueprint 注册、Python 回调、运行时输出、DFS Proto 传输和数据一致性。 |
| 新增复合传感器以实现同步采集 | 新增 `sensor.camera.rgbd`。一个 actor，两路 capture（RGB 和 Depth），一次 callback 返回两张子图。 |

建议保留依据和触发条件。示例中的待选方案不能直接写成已批准的决定。
