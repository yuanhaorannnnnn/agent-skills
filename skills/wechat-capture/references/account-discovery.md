# 发现同一公众号的文章

从一篇已知文章用 Camoufox 读出 `biz`（URL 中的 `__biz`）、昵称、`user_name`、`mid`、`idx` 和 `sn`，保留来源链接。仅有昵称时先找可核对账号的公开原文。未授权不读浏览历史、Cookie 或登录会话。

## 公开入口

1. 自定义主页 `https://mp.weixin.qq.com/mp/homepage?__biz=<BIZ>&hid=<N>`。在任务范围内检查 `hid=1..12`。解析 `var data` 的 `appmsg_list`，取 `title/link/sendtime/digest/itemidx`，解码 `&amp;`，链接用 HTTPS。主页可能只列精选旧文。
2. 专辑 `https://mp.weixin.qq.com/mp/appmsgalbum?__biz=<BIZ>&action=getalbum&album_id=<ID>`。ID 取自用户或公开页面，缺声明总数时无法确认完整性。
3. 搜狗微信 `https://weixin.sogou.com/weixin?type=2&query=<KEYWORD>`。用昵称、笔名和特征词搜索。核对 `span.all-time-y2`、`timeConvert` 和 `h3 a[href]`。在正常浏览器中从搜索结果打开短时效链接，解析后及时交给 `capture.py`。
4. 按原题检索规范链接 `https://mp.weixin.qq.com/s?__biz=...&mid=...&idx=...&sn=...`，回到原文核对。

## 去重与交付

同账号优先按 `mid` 和 `idx` 区分同批多篇。缺标识时以解码后去标签、标点和空格的标题查重。保留各入口出处。

发现清单每篇记录 `source, title, url, date, status`。按已指定目录和数量采集，汇总各入口数量、去重总数和 `captured / blocked / skipped`。遇 `wappoc_appmsgcaptcha` 或“环境异常”停止该篇。视频仅取得元数据时标为 `video-only`。只报告公开发现范围。
