# Run from a fresh checkout with Node.js 24, npm, Python 3.12+ (pip), and Windows PowerShell 5.1+.
[CmdletBinding()]
param([string]$Python = 'python', [switch]$SkipWeb, [switch]$SkipInstaller)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$root = (Get-Location).Path
function Confirm-Step([string]$name) {
    if ($LASTEXITCODE -ne 0) { throw "$name failed (exit $LASTEXITCODE)" }
}
function Expand-Pinned([string]$id, [string]$uri, [string]$digest, [string]$dest) {
    $archive = "work\cache\$id.zip"
    if (!(Test-Path -LiteralPath $archive)) {
        curl.exe -fsSL --retry 3 $uri -o $archive
        Confirm-Step "download $id"
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash -ne $digest) { throw "Checksum mismatch for $id" }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    tar.exe -xf $archive -C $dest
    Confirm-Step "extract $id"
}
New-Item -ItemType Directory -Force -Path work/cache,work/native,release | Out-Null
if (!$SkipWeb) {
    npm.cmd ci --no-fund --no-audit
    Confirm-Step 'npm ci'
    npm.cmd run build
    Confirm-Step 'bundling UI'
}
if (!(Test-Path -LiteralPath 'dist/index.html')) { throw 'Build the UI first' }
Expand-Pinned wv 'https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/1.0.4402.50/microsoft.web.webview2.1.0.4402.50.nupkg' 'CE932A5FC2E49A050839434EEC3D31F8FF0B7CB8E2FFCC79CB541B256F4B1F2B' work/wv
Copy-Item work/wv/lib/net462/Microsoft.Web.WebView2.Core.dll,work/wv/lib/net462/Microsoft.Web.WebView2.WinForms.dll,work/wv/runtimes/win-x64/native/WebView2Loader.dll,work/wv/LICENSE.txt,work/wv/NOTICE.txt -Destination work/native
Expand-Pinned python 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-embed-amd64.zip' '52B9775FE08EB7344068FB2EA161482CD78FDCCBBE921603271CD60AAAEC5964' work/python
$packages = 'work/python/Lib/site-packages'
& $Python -m pip install --disable-pip-version-check --only-binary=:all: --no-compile --require-hashes --no-deps --python-version 3.14 --platform win_amd64 --implementation cp --abi cp314 --target $packages -r packaging/windows.lock
Confirm-Step 'install pinned Windows wheels'
Set-Content -Encoding ascii -LiteralPath work/python/python314._pth -Value @('python314.zip','.','import site')
& .\work\python\python.exe -B -X utf8 packaging\notices.py
Confirm-Step 'license inventory and icon'
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /platform:x64 /codepage:65001 /win32icon:work\app.ico /out:PDFEditor.exe /r:work\native\Microsoft.Web.WebView2.Core.dll /r:work\native\Microsoft.Web.WebView2.WinForms.dll /r:System.Windows.Forms.dll /r:System.Drawing.dll desktop\Window.cs
Confirm-Step 'compile desktop client'
if (!$SkipInstaller) {
    Expand-Pinned inno 'https://api.nuget.org/v3-flatcontainer/tools.innosetup/6.7.3/tools.innosetup.6.7.3.nupkg' 'F780898E402FF80612CC8D9FCB8C6E02932BD1CB4C900FFDAA31F9341CFB49F4' work/inno
    & .\work\inno\tools\ISCC.exe /Qp packaging\Windows.iss
    Confirm-Step 'build setup'
    $exe = Get-Item -LiteralPath 'release\PDFEditor-1.0.0-Windows-x64-Setup.exe'
    Set-Content -LiteralPath "$root\release\SHA256SUMS.txt" -Encoding ascii -Value ((Get-FileHash -LiteralPath $exe.FullName).Hash.ToLowerInvariant() + '  ' + $exe.Name)
}
