# PDF Editor Desktop · 免费 PDF 编辑器

在 Windows 独立窗口里改 PDF 原文、批注、整理页面和转换文件。可以选用本机中文字体，也可以把两版 PDF 并排比较，检查改动。

**[下载 Windows x64 安装包](https://github.com/JACKjack403/how_to_edit_pdf_free/releases/download/v1.0.0/PDFEditor-1.0.0-Windows-x64-Setup.exe)**　·　[版本说明与 SHA-256 校验值](https://github.com/JACKjack403/how_to_edit_pdf_free/releases/tag/v1.0.0)　·　[反馈问题](https://github.com/JACKjack403/how_to_edit_pdf_free/issues)

![打开中文示例 PDF，左侧为页面缩略图，顶部为常用编辑工具](docs/editor.png)

## 安装与使用

1. 下载上面的安装程序，按提示安装到当前用户目录。安装包内含应用所需的 Python 环境，无需自行安装 Node.js 或 Python。
2. 从开始菜单打开 **PDF Editor Desktop**。选择 PDF，点「编辑」→「编辑文本」，再选要改的文字。建议首次编辑时另存副本。
3. 点击顶栏「桌面工具」打开文件处理面板。生成的 PDF 可以另存或在编辑器中打开。清理空白页会直接修改当前工作区，支持 Ctrl+Z 撤销。

**运行环境**　Windows 10/11 x64、.NET Framework 4.8 和 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)。初版安装包未做代码签名。只有 Office 转 PDF 需要本机安装对应的 Microsoft Office 桌面应用，请仅打开可信 Office 文件。

## 可以做什么

基础编辑器支持修改文字和图片、高亮和便签、手写签名、表单填写、合并和拆分、裁剪和重排页面，以及简体中文和英文 OCR。

| 桌面工具 | 用法 |
| --- | --- |
| 系统字体 | 搜索 Windows 字体，把允许嵌入且兼容的字型加入编辑器。 |
| 版本对比 | 选择另一份 PDF，生成左右并排的差异报告，标出新增、删除和有变化的页面。 |
| 清理空白页 | 按非白像素比例筛选候选页，查看缩略图后确认删除。 |
| 提取图片 | 批量提取多份 PDF 的内嵌位图，按文档分文件夹打包为 ZIP。 |
| PDF 转 Word | 导出可编辑的 DOCX，复杂排版可能发生变化。 |
| 表格转 Excel | 将每个识别到的表格写入独立工作表，按文本保留前导零。 |
| 扫描纠偏 | 根据文字行和表格线校正倾斜。校正页会转成图像，建议先纠偏再做 OCR。 |
| 多页合一与小册子 | 支持 A4 纸 2、4、6、9 合 1，或自动补白并按双面折页顺序排版。 |
| 目标大小压缩 | 按 KB 或 MB 设定目标。若无法达到，返回尝试过的最小结果并提示。 |
| Office 转 PDF | 从 DOC、DOCX、XLS、XLSX、PPT、PPTX 生成 PDF。 |

![深色主题下的桌面工具与小册子排版结果](docs/tools.png)

## 文件与隐私

桌面程序通过仅监听本机回环地址的服务处理文件，不需要注册账号。工作区恢复数据、字体库和日志可能保存在安装目录的 `work` 下。请勿把这个目录或含有私人内容的截图附在公开反馈里。截图使用自制演示数据。

桌面工具单次输入合计上限为 512 MB，实际容量也受可用内存限制。OCR 增加可搜索文字层，不能直接改变扫描图片里的字。转换后的表格、版式和分页请在使用前核对。

## 源码与许可

本项目是 [JhuoW/PDF-Editor](https://github.com/JhuoW/PDF-Editor) 的独立 Windows 衍生版，移植了 [BentoPDF](https://github.com/alam00000/bentopdf) 的部分处理逻辑。2026-12-19 的修改包括桌面窗口、本地处理服务、十组桌面工具、深色主题和底栏调整。保留上游作者的权利和许可声明。

[从源码构建](desktop/README.md)　·　[第三方组件及上游版本](THIRD_PARTY.md)　·　[GNU AGPL v3](LICENSE)
