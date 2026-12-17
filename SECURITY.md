# 安全策略

## 支持的版本

| 版本 | 是否接收安全修复 |
| --- | --- |
| 1.4.x | 是 |
| < 1.4 | 否 |

## 报告安全问题

请不要在公开 Issue 中披露漏洞细节、真实笔记或密钥。

请优先使用 GitHub 仓库的 **Security → Advisories → Report a vulnerability** 私下报告。报告时请包含：

- 影响版本与 Windows 版本；
- 复现步骤（使用虚构数据）；
- 影响范围与可能的利用方式；
- 如有可能，提供最小修复建议。

## 安全设计说明

- 本地服务只监听 `127.0.0.1`（默认端口 `18763`，可用 `LEAF_PORT` 覆盖）。
- 所有 POST 请求要求 `X-Leaf: 1`，且 `Origin` 必须是本机页面或已加载的扩展程序 `chrome-extension://lgggnmoaofcgfjfgbbnbfpdpfogalcjk`；Host 头也会校验，以防 DNS rebinding。
- API Key 只保存在服务进程内存中，不写入 `settings.json`、日志或仓库。
- 非本机接口地址必须使用 HTTPS（`http://127.0.0.1`、`http://localhost` 等本地地址除外）。
- 扩展只申请 `activeTab`、`scripting`、`tabCapture`、`offscreen`、`storage` 权限，不读取 Cookie，不向外部服务器上传数据。
- 页面与模型生成内容均按不可信文本处理；联网检索结果在提示词中被标记为不可信引用。

## 使用注意

- 使用外部 API 模式时，字幕、转录文本、画面文字、摘要片段和问题会发送到所配置的服务，请自行评估隐私与费用。
- 笔记数据库与截图未加密；共享电脑请自行限制对 `library/` 目录的访问。
- 生成的笔记、OCR、核查结论和复习题可能出错，重要内容请核对原始出处。
- 浏览器插件只应采集你有权访问与处理的内容；录制画面时请避免录入私人信息。
