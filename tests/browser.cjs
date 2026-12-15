// Optional integration test. Start only the local bridge and feed its URL on stdin.
const {chromium}=require("playwright");
const fs=require("node:fs");
const assert=require("node:assert/strict");
(async()=>{
  const url=fs.readFileSync(0,'utf8').trim();
  assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/#[a-f0-9]{64}$/);
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1250,height:800}});
    const externals=[],errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    await page.route('**/*',route=>{
      const dest=route.request().url();
      if(dest.startsWith(new URL(url).origin+'/'))return route.continue();
      externals.push(new URL(dest).origin);
      return route.abort();
    });
    await page.goto(url);
    await page.waitForSelector('#welcome',{state:'visible'});
    await page.waitForSelector('#center[open]');
    assert.equal(await page.locator('#install').isDisabled(),true);
    await page.click('input[value="9B"]');
    await page.selectOption('#extra','video');
    await page.selectOption('#acceleration','cuda');
    assert.match(await page.textContent('#quantity'),/12.55 GB/);
    await page.check('#consent');
    assert.equal(await page.locator('#install').isEnabled(),true);
    if(process.env.NIVRA_CENTER)await page.screenshot({path:process.env.NIVRA_CENTER});
    await page.click('#leave');
    if(process.env.NIVRA_SNAPSHOT)await page.screenshot({path:process.env.NIVRA_SNAPSHOT});
    const [report]=await Promise.all([page.waitForEvent('popup'),page.click('a.report')]);
    await report.waitForLoadState('load');
    assert.equal(report.url(),new URL(url).origin+'/report');
    assert.match(await report.title(),/GPT-4o/);
    assert.ok(await report.evaluate(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)));
    assert.equal(await report.locator('#scores tbody tr').count(),30);
    assert.equal(await report.locator('script').count(),0);
    await report.waitForFunction(()=>document.querySelector('video')?.readyState>=1,undefined,{timeout:5000});
    assert.equal(await report.locator('video').evaluate(v=>v.duration),5);
    assert.deepEqual(await report.locator('video').evaluate(v=>[v.videoWidth,v.videoHeight]),[384,384]);
    assert.ok(await report.evaluate(()=>performance.getEntriesByType('resource').every(e=>!/^https?:/.test(e.name))));
    if(process.env.NIVRA_REPORT)await report.screenshot({path:process.env.NIVRA_REPORT});
    for(const width of [1220,390]) {
      await report.setViewportSize({width,height:815});
      assert.ok(await report.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
    await report.close();
    await page.fill('textarea','/calc 128 * 7');
    await page.press('textarea','Enter');
    await page.waitForSelector('article.answer:has-text("896")');
    await page.click('#new');
    await page.fill('textarea','/json {"key":"<img src=x onerror=alert()>"}');
    await page.click('#send');
    await page.waitForSelector('article pre');
    assert.equal(await page.locator('article img').count(),0);
    await page.click('[data-mode=video]');
    await page.selectOption('#seconds','10');
    assert.equal(await page.inputValue('#seconds'),'10');
    await page.click('[data-mode=chat]');
    await page.setInputFiles('#input',{name:'example.txt',mimeType:'text/plain',buffer:Buffer.from('Nivra')});
    await page.click('#files button');
    assert.equal(await page.locator('#files button').count(),0);
    await page.click('#about');await page.click('#close');
    assert.deepEqual(errors,[]);assert.deepEqual(externals,[]);
    console.log('Desktop interface OK. No external page requests.');
  }finally{await browser.close()}
})().catch(err=>{console.error(err.message);process.exitCode=1})
