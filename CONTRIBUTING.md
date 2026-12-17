# 贡献指南

感谢你愿意改进 VideoLeaf（拾页）。提交 Issue 或 Pull Request 前请阅读以下约定。

## 开发环境

- Windows 10（build 19041 或更新）/ Windows 11 x64
- Python 3.11 及以上（推荐 3.14）
- Node.js 20+（仅用于 JavaScript 语法检查，运行软件本身不需要）

```powershell
.\setup.ps1 -SkipModels        # 创建 .venv、安装依赖与 Playwright Chromium
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

运行 `python download_models.py --only base,whisper --only ffmpeg` 等可以只下载部分本地运行时；CI 与单元测试不需要任何模型文件。

## 代码约定

- 保持现有结构：`app.py`（本地 HTTP 服务与任务队列）、`engine.py`（转录/模型调用）、`books.py`（课程章节）、`study.py`（分节讲义/复习/问答/核查）、`importers.py`（文档提取）、`vision.py`（抽帧 OCR）、`ui/`（前端）、`extension/`（浏览器插件）。
- 不引入不必要的大规模重构；涉及导入路径、资源路径、启动器路径或插件配置的改动必须同步更新脚本和文档。
- 用户数据默认位于 `library/`，可通过环境变量 `LEAF_DATA` 重定向；测试必须使用临时目录。
- 本地服务仅监听 `127.0.0.1`，所有写操作经过 `X-Leaf` / `Origin` 校验，请勿放松这些检查。
- Python 代码保持标准库与 `requirements.txt` 中已声明的依赖，不要新增未登记的第三方包。
- 前端为原生 JavaScript，无构建步骤；修改后请执行 `node --check ui/*.js extension/*.js`。

## 隐私红线

提交内容中**绝对不能**包含：

- 真实笔记、学习记录、转录文本、SQLite 数据库及其备份；
- 导入的视频、音频、文档、OCR 截图；
- 浏览器配置、Cookie、缓存、登录信息；
- API Key、Token、密码、个人账号信息、个人电脑上的绝对路径；
- 模型权重（GGUF/BIN）、第三方运行时二进制、`runtime/`、`library/`、`browser-profile/`、`backup*/`、`*-dev/`、`stage/`、`.venv/`。

测试只能使用人工构造的虚构数据。CI 中不得使用真实 API Key，统一使用 `tests/helpers.py` 中的本地模拟服务。

## 测试要求

提交前请在干净环境中实际执行：

```powershell
.\.venv\Scripts\python.exe -m py_compile app.py engine.py books.py study.py importers.py vision.py download_models.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check ui\app.js
```

- 语音转录、画面 OCR、浏览器插件加载等依赖本机运行时/浏览器的测试默认跳过；
  配置好运行时后可将 `VIDEOLEAF_NETWORK_TESTS=1` 等环境变量打开联网核查测试（见 `tests/` 内注释）。
- 新功能请补充对应的单元测试或基于本地模拟 API 的端到端测试。

## Pull Request

1. Fork 仓库并从 `main` 创建分支。
2. 保持一次 PR 聚焦一个问题；在描述中说明改动原因、验证命令与实际结果。
3. 如改动用户可见行为，请同步更新 `README.md`、`README_EN.md` 与 `CHANGELOG.md`。
4. 确认隐私检查清单全部勾选。

## 行为准则

请保持尊重、建设性和耐心。涉及版权内容、绕过付费/登录限制或抓取私人数据的功能不会被接受。
