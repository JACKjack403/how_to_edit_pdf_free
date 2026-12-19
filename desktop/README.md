# 构建 Windows 桌面版

在 Windows x64 的干净检出目录中操作。准备 Node.js 24（含 npm）、Python 3.12 或更新版本（含 pip）、.NET Framework 4.8、Windows PowerShell 5.1 或 PowerShell 7，以及 Windows 自带的 tar 和 curl。运行端需要 WebView2。

## 构建

在仓库根目录执行以下命令。若 Python 命令不在 PATH 中，将 `-Python` 的值换为可执行文件的完整路径。

~~~powershell
.\packaging\Build.ps1 -Python python
~~~

构建脚本会执行 npm ci 和生产构建，校验下载的 WebView2 SDK、嵌入式 Python、依赖 wheel 和 Inno Setup，生成许可清单，再编译 .NET 窗口与安装包。用 `-SkipInstaller` 可仅编译本地应用。首次构建需要联网。更改依赖时请使用新的构建目录，避免旧包残留。

- 本地程序为根目录的 PDFEditor.exe，运行时需要保留 dist、desktop 和 work。
- 安装程序和 SHA-256 清单位于 release。安装程序仅安装到当前用户目录，不包含 Office 或 WebView2 Runtime。
- 桌面应用的版本在 package.json、package-lock.json、packaging/Windows.iss 及 Build.ps1 中维护。发布新版本时请同步修改 README 和来源链接。

## 验证

~~~powershell
npm.cmd run lint
npm.cmd run check:i18n
npm.cmd run test:run -- --maxWorkers=3
.\PDFEditor.exe --check | Out-Null
Get-Content work\window-check.txt
.\work\python\python.exe -B -X utf8 desktop\test_batch.py
.\work\python\python.exe -B -X utf8 desktop\verify.py --office
node desktop\desktop-check.cjs
~~~

窗口自检在独立配置中验证 11 个入口和系统字体，退出码应为 0。verify.py 在 work/samples 生成演示文件。省略 `--office` 可跳过 Office 自动化。最后一项端到端检查还需要本机 Chrome、微软雅黑和 Word，并使用上一步的样例。请勿将 work、配置文件、私人 PDF 和日志提交到仓库。

## 模块

- desktop/Window.cs 创建 WebView2 窗口，并为本次会话启动本机服务。服务优先使用 127.0.0.1 上的 42197 端口，被占用时改用空闲端口。
- desktop/server.py 提供 dist 静态页面，并对工具请求校验来源和临时密钥。直接启动 Vite 仅提供基础编辑器。
- desktop/tools_local.py 负责字体、页面对比、空白页检测、批量提图、转换与排版。desktop/office.py 使用单独进程调用本机 Office。
- desktop/batch_pdf.py 使用 Windows 文件夹选择器指定输出位置。逐份校验打开密码与文档权限，按独占创建模式保存副本。测试使用临时生成的文档。
- src/desktop 接入现有编辑器的导出和撤销流程。安装构建保留第三方声明，详见 [来源说明](../THIRD_PARTY.md)。
