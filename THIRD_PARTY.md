# 来源与第三方声明

PDF Editor Desktop v1.1.1 以 [GNU Affero General Public License v3.0](LICENSE) 分发。原始文件和第三方组件的版权归各自权利人所有。仓库中的 LICENSE 包含完整许可和无担保声明。

## 上游代码和修改

- [JhuoW/PDF-Editor，160532b92648](https://github.com/JhuoW/PDF-Editor/tree/160532b926486fc277942bb5f1e0355c17df93d5) · AGPL-3.0。沿用其编辑器和测试夹具，保留原有文件中的版权和许可证。测试字体的声明位于 [OFL.txt](tests/fixtures/fonts/OFL.txt)。
- [alam00000/bentopdf，892157b8dc04](https://github.com/alam00000/bentopdf/tree/892157b8dc042c5b27b67604aea842cac3ca20fb) · AGPL-3.0 开源版本。参考并移植 [页面配对](https://github.com/alam00000/bentopdf/blob/892157b8dc042c5b27b67604aea842cac3ca20fb/src/js/compare/engine/pair-pages.ts)、[空白页检测](https://github.com/alam00000/bentopdf/blob/892157b8dc042c5b27b67604aea842cac3ca20fb/src/js/logic/remove-blank-pages-page.ts) 和 [小册子页序](https://github.com/alam00000/bentopdf/blob/892157b8dc042c5b27b67604aea842cac3ca20fb/src/js/logic/pdf-booklet-page.ts)。图片提取等处理流程改用本地 Python 组件。未附带 Hyper Compress 或 Kura。
- JACKjack403 于 2026-12-19 发布的修改涉及 Windows 宿主、桌面工具、转换服务、交互、主题、测试及安装脚本。v1.1.0 增加了本地批量导出工具并更换应用图标。v1.1.1 修复嵌套页面中的文字绘制顺序与编辑框定位。该版本由本仓库独立维护。

## 源码和随附许可

[本版本完整源码及构建脚本](https://github.com/JACKjack403/how_to_edit_pdf_free/tree/v1.1.1) 与安装包一同发布。前端的准确版本与完整性摘要见 [package-lock.json](package-lock.json)，Windows Python 二进制依赖见 [windows.lock](packaging/windows.lock)。保留安装目录下的 LICENSE、ThirdParty.txt、dist/licenses、work/native 及 Python 各包的许可文件。

| 组件 | 用途与来源 |
| --- | --- |
| MuPDF.js 1.28.1、PyMuPDF 1.28.2 | PDF 解析、渲染和处理。使用 AGPL 许可。[MuPDF 源码](https://github.com/ArtifexSoftware/mupdf/tree/1.28.1) · [PyMuPDF 源码](https://github.com/pymupdf/PyMuPDF/tree/1.28.2) · [PyMuPDF 源码发行包](https://pypi.org/project/PyMuPDF/1.28.2/#files) |
| PDF.js、Tesseract.js、语言数据 | 阅读与 OCR，Apache-2.0。资源附带的独立字体和数据声明保留在 dist 中。 |
| React、pdf-lib、fflate、Tiptap 等 | 界面、编辑与压缩。安装目录 ThirdParty.txt 汇总前端依赖许可。 |
| CPython 3.14.11 | Windows 嵌入式发行版，保留 Python 的 LICENSE.txt。[源码和发行文件](https://www.python.org/downloads/release/python-31411/) |
| pdf2docx、python-docx、openpyxl、OpenCV、NumPy、fontTools、pywin32 等 | 文档转换、图像处理、字体及 Office 接口。原始许可保存在相应包和 ThirdParty.txt。 |
| Microsoft.Web.WebView2 1.0.4402.50 | Windows 宿主 SDK。保留 work/native 中的 LICENSE.txt 和 NOTICE.txt。系统 WebView2 Runtime 和 Microsoft Office 由用户单独安装。 |
| Inno Setup | 安装包由 [Inno Setup](https://jrsoftware.org/isinfo.php) 制作，编译工具不作为项目源代码发布。 |
