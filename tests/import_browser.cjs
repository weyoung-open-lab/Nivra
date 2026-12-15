const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 const url=fs.readFileSync(0,'utf8').trim();
 assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/#[a-f0-9]{64}$/);
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
  const page=await browser.newPage({viewport:{width:1110,height:800}});
  const failures=[];
  page.on('pageerror',err=>failures.push(err.message));
  await page.route('**/*',r=>r.request().url().startsWith(new URL(url).origin+'/')?r.continue():r.abort());
  await page.goto(url);
  for(const k of ['4B','9B']){
   if(k==='9B')await page.click('#manage');
   await page.waitForSelector('#center[open]');
   await page.check('input[value="'+k+'"]');
   assert.equal(await page.textContent('#install'),'离线导入');
   assert.equal(await page.isVisible('#consent'),false);
   const payload=page.waitForRequest(r=>r.url().endsWith('/install'));
   await page.click('#install');
   const options=JSON.parse((await payload).postData());
   assert.equal(options.local,true);
   assert.equal(options.consent,false);
   await page.waitForSelector('#center',{state:'hidden',timeout:8000});
   assert.equal(await page.inputValue('#model'),k);
  }
  assert.ok(await page.isVisible('#reasonBox'));
  await page.selectOption('#model','4B');
  assert.equal(await page.isVisible('#reasonBox'),false);
  await page.click('[data-mode=video]');
  await page.selectOption('#render','diffusion');
  await page.waitForSelector('#center[open]');
  await page.waitForFunction(()=>document.querySelector('#extra').value==='video');
  assert.ok(await page.isDisabled('#install'));
  assert.deepEqual(failures,[]);
  console.log('Offline import, model switching, and Studio component prompt OK');
 } finally {await browser.close()}
})().catch(err=>{console.error(err.message);process.exitCode=1})
