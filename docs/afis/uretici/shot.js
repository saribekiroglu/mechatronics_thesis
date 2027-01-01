const {chromium}=require('playwright');(async()=>{const m=process.argv[2];const b=await chromium.launch({args:['--allow-file-access-from-files']});
for(const n of process.argv[3].split(',')){const p=await b.newPage({viewport:{width:1588,height:2245},deviceScaleFactor:.5});await p.goto('file:///home/user/p/web/'+n+'.html');await p.evaluate(()=>document.fonts.ready);
const o=await p.evaluate(()=>[...document.querySelectorAll('h1,.sub,.lb,.ft>*,.c,.lane,.top span,.cap')].filter(e=>{const r=e.getBoundingClientRect();return r.left<30||r.right>1560||r.bottom>2220||e.scrollWidth>e.clientWidth+1&&e.clientWidth>0&&getComputedStyle(e).display!='inline'}).map(e=>e.innerText.slice(0,40)));console.log(n,JSON.stringify(o));
if(m=='png')await p.screenshot({path:'/home/user/p/p'+n+'.png',clip:{x:0,y:0,width:1587,height:2245}});else await p.pdf({path:'/home/user/p/p'+n+'.pdf',width:'420mm',height:'594mm',printBackground:true,preferCSSPageSize:true,pageRanges:'1'});await p.close()}
await b.close()})()
