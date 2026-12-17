# 技术写作样本

重要长文按读者和任务选一两篇，观察材料顺序、证据密度和取舍。项目事实、指标和验收标准只取自本项目。

| 用途 | 原文 | 可借鉴的写法 |
|---|---|---|
| 性能与负载 | [陈皓 · 12306](https://coolshell.cn/articles/6470.html) | 从访问峰值和一致性要求出发，按瓶颈所在层解释数量级。 |
| 性能测试 | [陈皓 · 性能测试应该怎么做](https://coolshell.cn/articles/17381.html) | 把平均值、吞吐、延迟与成功率放回同一组测试条件。 |
| 仿真架构 | [美团 · 无人车引擎](https://tech.meituan.com/2020/11/27/self-driving-in-simulation-system.html) | 对照车载与离线环境，由差异引出引擎边界。 |
| 技术机制 | [阮一峰 · DNS 查询](https://www.ruanyifeng.com/blog/2022/08/dns-query.html) | 用一个域名和 dig 串起一次完整查询。 |
| 架构演化 | [Martin Kleppmann · Logs](https://martin.kleppmann.com/2015/05/27/logs-for-data-infrastructure.html) | 从简单数据库逐步加入缓存与索引，再解释日志同步。 |
| 实验设计 | [Brendan Gregg · Performance Analysis](https://www.brendangregg.com/methodology.html) | 先定问题和 workload，再选指标、实验与停止条件。 |
| 事故解释 | [Cloudflare · Control Plane Outage](https://blog.cloudflare.com/post-mortem-on-cloudflare-control-plane-and-analytics-outage/) | 对照预期与实际行为，沿依赖链说明影响、恢复和推测。 |
| 事故复盘 | [Google SRE · Postmortem Culture](https://sre.google/workbook/postmortem-culture/) | 面向未来接手者写当时的判断和能改变下次结果的行动。 |
| 故障排查 | [Julia Evans · Debugging](https://jvns.ca/blog/2015/11/22/how-i-got-better-at-debugging/) | 沿一个 bug 展示工具、观察和改变判断的证据。 |
| 开发记录 | [Simon Willison · How I build a feature](https://simonwillison.net/2022/Jan/12/how-i-build-a-feature/) | 从 issue 串到测试、实现、文档、提交、发布和演示。 |
