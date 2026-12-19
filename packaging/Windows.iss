[Setup]
AppId={{0527DF67-5BEF-4EFC-AA30-6906C205E7EC}
AppName=PDF Editor Desktop
AppVersion=1.1.1
AppPublisher=JACKjack403
AppPublisherURL=https://github.com/JACKjack403/how_to_edit_pdf_free
AppSupportURL=https://github.com/JACKjack403/how_to_edit_pdf_free/issues
AppUpdatesURL=https://github.com/JACKjack403/how_to_edit_pdf_free/releases
DefaultDirName={localappdata}\Programs\PDFEditorDesktop
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\PDFEditor.exe
SetupIconFile=..\work\app.ico
OutputDir=..\release
OutputBaseFilename=PDFEditor-1.1.1-Windows-x64-Setup
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
DisableWelcomePage=no
LicenseFile=..\LICENSE
ChangesAssociations=no
UsePreviousAppDir=no
CreateUninstallRegKey=not TestMode
Uninstallable=not TestMode
CloseApplications=no
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "..\PDFEditor.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\*"; DestDir: "{app}\dist"; Flags: recursesubdirs ignoreversion
Source: "..\desktop\server.py"; DestDir: "{app}\desktop"; Flags: ignoreversion
Source: "..\desktop\tools_local.py"; DestDir: "{app}\desktop"; Flags: ignoreversion
Source: "..\desktop\office.py"; DestDir: "{app}\desktop"; Flags: ignoreversion
Source: "..\desktop\batch_pdf.py"; DestDir: "{app}\desktop"; Flags: ignoreversion
Source: "..\work\native\*"; DestDir: "{app}\work\native"; Flags: ignoreversion
Source: "..\work\python\*"; DestDir: "{app}\work\python"; Excludes: "__pycache__,*.pyc,*.pyo,\Lib\site-packages\bin,\Lib\site-packages\share,opencv_videoio_ffmpeg*.dll,pythonwin.exe,pythonservice.exe"; Flags: recursesubdirs ignoreversion
Source: "..\work\ThirdParty.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD_PARTY.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\PDF Editor Desktop"; Filename: "{app}\PDFEditor.exe"; WorkingDir: "{app}"; Check: not TestMode
Name: "{userdesktop}\PDF Editor Desktop"; Filename: "{app}\PDFEditor.exe"; WorkingDir: "{app}"; Tasks: desktopicon; Check: not TestMode

[Run]
Filename: "{app}\PDFEditor.exe"; Description: "Open PDF Editor Desktop"; Flags: postinstall nowait skipifsilent; Check: not TestMode

[Code]
function TestMode: Boolean;
begin
  Result := ExpandConstant('{param:SMOKETEST|0}') = '1';
end;
