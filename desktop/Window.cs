using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Windows.Forms;
using System.Threading.Tasks;
using System.Runtime.InteropServices;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

static class Launch {
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode)] static extern bool SetDllDirectory(string path);
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr hwnd);
    [STAThread] static void Main(string[] args) {
        Directory.SetCurrentDirectory(AppDomain.CurrentDomain.BaseDirectory);
        bool check=args.Length>0 && args[0]=="--check";
        foreach(var instance in Process.GetProcessesByName(Process.GetCurrentProcess().ProcessName)){
            if(!check && instance.Id!=Process.GetCurrentProcess().Id && instance.MainWindowHandle!=IntPtr.Zero && instance.MainWindowTitle=="PDF 编辑器"){
                SetForegroundWindow(instance.MainWindowHandle);return;
            }
        }
        SetProcessDPIAware();
        var runtime=Path.GetFullPath(@"work\native");
        SetDllDirectory(runtime);
        AppDomain.CurrentDomain.AssemblyResolve += delegate(object o, ResolveEventArgs a) {
            var name = new System.Reflection.AssemblyName(a.Name).Name;
            if(name!="Microsoft.Web.WebView2.Core" && name!="Microsoft.Web.WebView2.WinForms")return null;
            return System.Reflection.Assembly.LoadFrom(Path.Combine(runtime,name+".dll"));
        };
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        try { Run(check); } catch(Exception e) { Report(check,e); }
    }
    public static void Report(bool check,Exception e) {
        File.WriteAllText(@"work\window-error.log",e.ToString());
        if(!check) MessageBox.Show(e.Message,"PDF 编辑器",MessageBoxButtons.OK,MessageBoxIcon.Error);
        Environment.ExitCode=1;
    }
    [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
    static void Run(bool check) { Application.Run(new Editor(check)); }
}
class Editor : Form {
    WebView2 view = new WebView2();
    Process server;
    bool check,closing,asking;
    public Editor(bool test) {
        check=test;
        Text="PDF 编辑器";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        StartPosition=FormStartPosition.CenterScreen;
        ClientSize=new Size(Math.Min(1380,Screen.PrimaryScreen.WorkingArea.Width-60),Math.Min(900,Screen.PrimaryScreen.WorkingArea.Height-90));
        MinimumSize=new Size(760,540);
        if(check){Opacity=0;ShowInTaskbar=false;}
        view.Dock=DockStyle.Fill;
        Controls.Add(view);
        Shown+=Start;
        FormClosing+=ConfirmExit;
        FormClosed+=delegate {
            if(server!=null && !server.HasExited)server.StandardInput.Close();
            view.Dispose();
        };
    }
    async void ConfirmExit(object sender,FormClosingEventArgs e) {
        if(closing || check || view.CoreWebView2==null || e.CloseReason!=CloseReason.UserClosing) return;
        e.Cancel=true;
        if(asking)return;
        asking=true;
        string dirty="true";
        try{dirty=await view.ExecuteScriptAsync("document.body.dataset.pdfDirty==='true'||!!document.querySelector('.dt-spin')");}
        catch(Exception){}
        asking=false;
        if(dirty!="false" && MessageBox.Show(this,"还有未保存的修改或正在处理的任务。确定要退出吗？","PDF 编辑器",MessageBoxButtons.YesNo,MessageBoxIcon.Warning,MessageBoxDefaultButton.Button2)!=DialogResult.Yes)return;
        closing=true;Close();
    }
    async void Start(object sender,EventArgs ev) {
        try {
            var info=new ProcessStartInfo(Path.GetFullPath(@"work\python\python.exe"),@"-B -X utf8 -u desktop\server.py"){
                CreateNoWindow=true,UseShellExecute=false,RedirectStandardInput=true,RedirectStandardOutput=true,RedirectStandardError=true
            };
            var log=check?@"work\check-server.log":@"work\server.log";
            info.EnvironmentVariables["PDF_EDITOR_HWND"]=Handle.ToInt64().ToString();
            server=Process.Start(info);
            server.ErrorDataReceived+=delegate(object o,DataReceivedEventArgs e){if(e.Data!=null)try{File.AppendAllText(log,e.Data+Environment.NewLine);}catch(IOException){}};
            server.BeginErrorReadLine();
            var line=await server.StandardOutput.ReadLineAsync();
            if(line==null)throw new Exception("无法启动本地处理服务，请检查 work 目录和构建文件。");
            var parts=line.Split(' ');
            if(parts.Length!=2 || !parts[0].StartsWith("127.0.0.1:") || parts[1].Length!=64) throw new Exception("本地服务初始化失败。");
            var origin="http://"+parts[0]+"/";

            var drain = server.StandardOutput.ReadToEndAsync();
            var env=await CoreWebView2Environment.CreateAsync(null,Path.GetFullPath(check?@"work\check-profile":@"work\profile"));
            await view.EnsureCoreWebView2Async(env);
            var core=view.CoreWebView2;
            core.Settings.IsStatusBarEnabled=false;
            core.Settings.IsZoomControlEnabled=false;
            core.Settings.AreBrowserAcceleratorKeysEnabled=false;
            core.Settings.IsPasswordAutosaveEnabled=false;
            core.Settings.IsGeneralAutofillEnabled=false;
            core.NewWindowRequested+=delegate(object o,CoreWebView2NewWindowRequestedEventArgs e){e.Handled=true;};
            core.NavigationStarting+=delegate(object o,CoreWebView2NavigationStartingEventArgs e){
                if(!e.Uri.StartsWith(origin,StringComparison.Ordinal))e.Cancel=true;
            };
            core.DownloadStarting+=SaveFile;
            await core.AddScriptToExecuteOnDocumentCreatedAsync("if(location.origin==='"+origin.TrimEnd('/')+"'&&window===top)Object.defineProperty(window,'pdfDesktopKey',{value:'"+parts[1]+"'})");
            core.Navigate(origin);
            if(check) {
                for(int i=0;i<100;i++){
                    await Task.Delay(150);
                    if(await core.ExecuteScriptAsync("!!document.querySelector('[aria-label=\"桌面工具\"]')")=="true") {
                        await core.ExecuteScriptAsync("document.querySelector('[aria-label=\"桌面工具\"]').click()");
                        await Task.Delay(900);
                        var result=await core.ExecuteScriptAsync("document.querySelectorAll('.dt-tools nav button').length");
                        if(result!="11")throw new Exception("Desktop tools not found: "+result);
                        await core.ExecuteScriptAsync("document.querySelectorAll('.dt-tools nav button')[3].click()");
                        await Task.Delay(250);
                        if(await core.ExecuteScriptAsync("!!document.querySelector('.dt-batch input[webkitdirectory]')")!="true")
                            throw new Exception("Batch folder selection not found.");
                        using(var fs=File.Create(@"work\window-check.png")) await core.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png,fs);
                        await core.ExecuteScriptAsync("document.querySelector('.dt-tools nav button').click()");
                        var fontCount="0";
                        for(int n=0;n<120;n++){
                            await Task.Delay(150);
                            fontCount=await core.ExecuteScriptAsync("document.querySelectorAll('.dt-tools select option').length");
                            if(fontCount!="0")break;
                        }
                        if(fontCount=="0")throw new Exception("Unable to list desktop fonts. "+await core.ExecuteScriptAsync("document.querySelector('.dt-tools section').innerText"));
                        File.WriteAllText(@"work\window-check.txt","WebView2 OK. Tools: "+result+"; Fonts: "+fontCount);
                        closing=true;Close();return;
                    }
                }
                throw new Exception("WebView2 initialization timed out.");
            }
        } catch(Exception e){ Launch.Report(check,e); closing=true;Close(); }
    }
    void SaveFile(object sender,CoreWebView2DownloadStartingEventArgs e){
        var wait=e.GetDeferral();
        e.Handled=true;
        BeginInvoke(new Action(delegate {
            try{
                using(var dialog=new SaveFileDialog()){
                    dialog.FileName=Path.GetFileName(e.ResultFilePath);
                    dialog.DefaultExt=Path.GetExtension(dialog.FileName).TrimStart('.');
                    dialog.OverwritePrompt=true;
                    dialog.RestoreDirectory=true;
                    if(dialog.ShowDialog(this)==DialogResult.OK)e.ResultFilePath=dialog.FileName;
                    else e.Cancel=true;
                }
            } finally {wait.Complete();}
        }));
    }
}
