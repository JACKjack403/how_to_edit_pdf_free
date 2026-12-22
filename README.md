# PDF Editor Desktop · 免费 PDF 编辑器

[中文使用指南](#安装与使用) · [English guide](#english)

在 Windows 上直接修改 PDF 里的文字和图片，用本机中文字体补字，再把修改前后的文件并排对比。还可以给扫描件加上可搜索的文字层，或把表格提取到 Excel。

Edit text and images in a PDF on Windows, use installed Chinese fonts and compare two revisions side by side. Make scans searchable with OCR or extract tables into Excel.

**[下载 Windows x64 安装包 / Download for Windows x64](https://github.com/JACKjack403/how_to_edit_pdf_free/releases/download/v1.1.1/PDFEditor-1.1.1-Windows-x64-Setup.exe)**　·　[版本说明与 SHA-256 校验值](https://github.com/JACKjack403/how_to_edit_pdf_free/releases/tag/v1.1.1)　·　[反馈问题](https://github.com/JACKjack403/how_to_edit_pdf_free/issues)

![打开中文示例 PDF，左侧为页面缩略图，顶部为常用编辑工具](docs/editor.png)

## v1.1.1 修复内容

- 修复部分带背景的 PDF 中，删除一个词后整段文字被背景遮住的问题。预览和导出使用相同的绘制顺序。
- 修复编辑原文时蓝色虚线框偏高的问题。选框会根据字形的实际位置调整，原文排版保持不变。

## 安装与使用

1. 下载上面的安装程序，按提示安装到当前用户目录。安装包内含应用所需的 Python 环境，无需自行安装 Node.js 或 Python。
2. 从开始菜单打开 **PDF Editor Desktop**。选择 PDF，点「编辑」→「编辑文本」，再选要改的文字。建议首次编辑时另存副本。
3. 点击顶栏「桌面工具」打开文件处理面板。生成的 PDF 可以另存或在编辑器中打开。清理空白页会直接修改当前工作区，支持 Ctrl+Z 撤销。

**运行环境**　Windows 10/11 x64、.NET Framework 4.8 和 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)。本版安装包未做代码签名。只有 Office 转 PDF 需要本机安装对应的 Microsoft Office 桌面应用，请仅打开可信 Office 文件。

## 可以做什么

基础编辑器支持修改文字和图片、高亮和便签、手写签名、表单填写、合并和拆分、裁剪和重排页面，以及简体中文和英文 OCR。

| 桌面工具 | 用法 |
| --- | --- |
| 系统字体 | 搜索 Windows 字体，把允许嵌入且兼容的字型加入编辑器。 |
| 版本对比 | 选择另一份 PDF，生成左右并排的差异报告，标出新增、删除和有变化的页面。 |
| 清理空白页 | 按非白像素比例筛选候选页，查看缩略图后确认删除。 |
| 批量移除打开密码 | 混选多个 PDF 或添加文件夹。自动跳过无需打开密码的文件，只导出通过密码及权限校验的副本。 |
| 提取图片 | 批量提取多份 PDF 的内嵌位图，按文档分文件夹打包为 ZIP。 |
| PDF 转 Word | 导出可编辑的 DOCX，复杂排版可能发生变化。 |
| 表格转 Excel | 将每个识别到的表格写入独立工作表，按文本保留前导零。 |
| 扫描纠偏 | 根据文字行和表格线校正倾斜。校正页会转成图像，建议先纠偏再做 OCR。 |
| 多页合一与小册子 | 支持 A4 纸 2、4、6、9 合 1，或自动补白并按双面折页顺序排版。 |
| 目标大小压缩 | 按 KB 或 MB 设定目标。若无法达到，返回尝试过的最小结果并提示。 |
| Office 转 PDF | 从 DOC、DOCX、XLS、XLSX、PPT、PPTX 生成 PDF。 |

![深色主题下的桌面工具与小册子排版结果](docs/tools.png)

## 批量移除打开密码

![混合选择 PDF，自动跳过无需密码的文件](docs/batch.png)

1. 打开「桌面工具」→「批量移除打开密码」。无需先打开文档。点击「选择文件」或「添加文件夹」，文件夹中的子目录也会扫描。
2. 无需输入密码就能打开的 PDF 会自动跳过，不生成副本。填写统一密码，个别文件密码不同时，在文件名旁单独填写即可。权限受限的文档需要所有者密码。
3. 选择输出文件夹，点击「导出无密码副本」。导出名为「原文件名-无密码.pdf」，遇到同名文件自动编号，原件不变。密码错误不影响其他文件，重新输入后只处理剩余文件。

密码只用于本次本地校验，批量导出完成后清空。仅处理有权导出的文件。无密码副本可被直接读取，请妥善保管。重写 PDF 可能使原有数字签名失效。

## 文件与隐私

桌面程序通过仅监听本机回环地址的服务处理文件，不需要注册账号。工作区恢复数据、字体库和日志可能保存在安装目录的 `work` 下。请勿把这个目录或含有私人内容的截图附在公开反馈里。截图使用自制演示数据。

桌面工具单次输入合计上限为 512 MB，实际容量也受可用内存限制。OCR 增加可搜索文字层，不能直接改变扫描图片里的字。转换后的表格、版式和分页请在使用前核对。

## 源码与许可

本项目是 [JhuoW/PDF-Editor](https://github.com/JhuoW/PDF-Editor) 的独立 Windows 衍生版，移植了 [BentoPDF](https://github.com/alam00000/bentopdf) 的部分处理逻辑。2026-12-19 的修改包括桌面窗口、本地处理服务、十一组桌面工具、深色主题和底栏调整。保留上游作者的权利和许可声明。

[从源码构建](desktop/README.md)　·　[第三方组件及上游版本](THIRD_PARTY.md)　·　[GNU AGPL v3](LICENSE)

## English

### Install and edit your first PDF

[Download the Windows x64 installer](https://github.com/JACKjack403/how_to_edit_pdf_free/releases/download/v1.1.1/PDFEditor-1.1.1-Windows-x64-Setup.exe) · [Release notes and SHA-256 checksum](https://github.com/JACKjack403/how_to_edit_pdf_free/releases/tag/v1.1.1) · [Report an issue](https://github.com/JACKjack403/how_to_edit_pdf_free/issues)

The desktop app runs on Windows 10 or 11 x64 with .NET Framework 4.8 and the [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/). The unsigned installer includes Python. You do not need to install Node.js or Python separately.

1. Install the app for your Windows account and open **PDF Editor Desktop** from the Start menu.
2. Open a PDF, choose 编辑 → 编辑文本 (Edit → Edit text) and select the text you want to change. Save a copy so you can compare it with the original.
3. Open 桌面工具 (Desktop tools) and choose 版本对比 (Compare versions). Select the other PDF to create a side-by-side report showing added, removed and changed pages.

### Choose a tool

| Task | What to use |
| --- | --- |
| Correct text or annotate a page | Edit existing text and images, add highlights and notes, draw a signature or fill in a form. You can import compatible Windows fonts that allow embedding. |
| Clean up a scan | Straighten tilted pages before running English or Simplified Chinese OCR. Deskewing turns pages into images. OCR adds a searchable text layer and leaves the lettering in the image unchanged. |
| Reorganize a document | Merge, split, crop or reorder pages. Review blank-page candidates as thumbnails before deleting them. Blank-page removal changes the current workspace and supports Ctrl+Z. |
| Reuse content | Export a document to Word, save each detected table to a separate Excel sheet or extract embedded images as a ZIP. Table cells are saved as text to preserve leading zeros. Check layout and pagination after conversion. |
| Prepare a printout | Fit 2, 4, 6 or 9 pages on an A4 sheet or arrange a booklet for double-sided printing and folding. |
| Reduce file size | Enter a target in KB or MB. If the target cannot be reached, the tool returns the smallest result it produced. |
| Convert Office files | Convert Word, Excel and PowerPoint files using the corresponding Microsoft Office desktop app installed on your PC. Only open trusted files. |

### Export unlocked copies with a password

Use 桌面工具 → 批量移除打开密码 to select PDFs or a folder, including subfolders. The tool skips files that open without a password. Supply a shared password or enter a different one for individual files. Restricted files require the owner password.

Select an output folder and click 导出无密码副本. The originals stay intact. Failed files can be retried separately. Passwords are checked locally and cleared after the batch finishes. Only export files you have permission to process. Protect the unlocked copies and verify any digital signatures, which may become invalid when a PDF is rewritten.

### Local files and privacy

The desktop service listens on the loopback interface. No account is required. Recovery data, fonts and logs may remain in the installation folder under `work`. Keep that folder and screenshots containing personal information out of public issue reports. Desktop tools accept up to 512 MB of combined input per operation, subject to available memory.

This Windows edition derives from [JhuoW/PDF-Editor](https://github.com/JhuoW/PDF-Editor) and incorporates processing logic from [BentoPDF](https://github.com/alam00000/bentopdf). See the [build guide](desktop/README.md), [third-party notices](THIRD_PARTY.md) and [GNU AGPL v3](LICENSE).
