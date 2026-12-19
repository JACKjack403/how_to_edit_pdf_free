const {chromium}=require('playwright');
const {spawn}=require('child_process');
const {once}=require('events');
const readline=require('readline');
const fs=require('fs');
(async()=>{
 const server=spawn('work/python/python.exe',['-X','utf8','-u','desktop/server.py'],{windowsHide:true,stdio:['pipe','pipe','inherit']});
 const [line]=await once(readline.createInterface(server.stdout),'line');
 const [host,key]=line.split(' ');
 let browser,page;
 try{
 browser=await chromium.launch({channel:'chrome',headless:true});
 page=await browser.newPage({locale:'zh-CN',viewport:{width:1420,height:940},acceptDownloads:true});
 page.setDefaultTimeout(30000);page.on('request',r=>{if(r.url().includes('/desktop/'))console.log('start',r.url())});page.on('response',r=>{if(r.url().includes('/desktop/'))console.log('status',r.status())});
 page.on('pageerror',e=>console.error('PAGE ERROR',e.message));
 page.on('console',e=>{if(e.type()==='error')console.error('console',e.text().slice(0,180))});
 await page.addInitScript(k=>{window.pdfDesktopKey=k;delete window.showSaveFilePicker;delete window.showOpenFilePicker;},key);
 await page.goto('http://'+host+'/');
 const L=q=>page.locator(q);
 const B=name=>page.getByRole('button',{name,exact:true});
 const tool=async name=>{await L('.dt-tools nav button').filter({hasText:name}).click();};
 await L('.main-toolbar input[type=file]').setInputFiles('work/samples/test.pdf');
 await L('canvas.page-canvas').first().waitFor();
 await B('桌面工具').click();
 await tool('系统字体');
 await L('[aria-label="搜索系统字体"]').fill('微软雅黑');
 await L('.dt-primary').filter({hasText:'微软雅黑'}).click();
 await page.waitForFunction(()=>document.querySelector('.dt-tools small')?.innerText.includes('已添加'));
 console.log('OK: system fonts',await L('.dt-tools small').textContent());
 for(const [name,format] of [['版本对比','pdf'],['清理空白页',''],['提取图片','zip'],['PDF 转 Word','docx'],['表格转 Excel','xlsx'],['扫描纠偏','pdf'],['多页合一','pdf'],['目标大小压缩','pdf'],['Office 转 PDF','pdf']]){
   await tool(name);
   if(name==='提取图片')await L('.dt-tools input[type=file]').setInputFiles('work/samples/other.pdf');
   if(name==='版本对比')await L('.dt-tools input[type=file]').setInputFiles('work/samples/other.pdf');
   if(name==='Office 转 PDF')await L('.dt-tools input[type=file]').setInputFiles('work/samples/sample.docx');
   if(name==='多页合一')await L('.dt-tools select').selectOption('book');
   if(name==='目标大小压缩'){await L('.dt-tools select').selectOption('KB');await L('.dt-tools input[type=number]').fill('102');}
   await L('.dt-tools fieldset button').click();
   await L('.dt-tools [role=status],.dt-tools [role=alert]').first().waitFor();
   if(await L('.dt-tools [role=alert]').count()) throw Error(name+': '+await L('.dt-tools [role=alert]').innerText());
   if(!format) {
     if(await L('.dt-blanks input:checked').count()!==1)throw Error('unexpected blank candidates');
     console.log('OK: blank page detection');continue;
   }
   const [dl]=await Promise.all([page.waitForEvent('download'),L('.dt-result button').first().click()]);
   const path='work/samples/ui-'+dl.suggestedFilename();
   await dl.saveAs(path);
   if(!path.endsWith('.'+format)||fs.statSync(path).size<50)throw Error('file '+path);
   console.log('OK: '+name,await L('.dt-result p').textContent());
 }
 await tool('清理空白页');await L('.dt-tools fieldset button').click();await L('.dt-delete').click();
 await L('.dt-tools').waitFor({state:'detached'});
 await B('桌面工具').click();await L('.dt-file b').filter({hasText:'4 页'}).waitFor();
 await B('关闭桌面工具').click();await page.keyboard.press('Control+z');await page.waitForTimeout(1400);
 await B('桌面工具').click();await L('.dt-file b').filter({hasText:'5 页'}).waitFor();
 console.log('OK: delete and undo');
 }catch(e){console.error(e);if(page){console.log((await page.locator('body').innerText()).slice(-530));await page.screenshot({path:'work/desktop-check-failure.png'});}process.exitCode=1;}
 finally{server.stdin.end();if(browser)await browser.close();}
})();
