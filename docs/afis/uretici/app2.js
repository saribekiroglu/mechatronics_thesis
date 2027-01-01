const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:3});
await p.goto('http://localhost:8123/');await p.waitForTimeout(2500);await p.evaluate(()=>{for(const e of document.querySelectorAll("section,div")){if(/^TEMİZLİK KALİTESİ/i.test(e.innerText.trim())){e.remove();break}}});console.log((await p.innerText('body')).slice(0,1500));await p.screenshot({path:'/home/user/p/appA.png'});
await b.close()})()
