import sys, json
from playwright.sync_api import sync_playwright
base=sys.argv[1]
fs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1280,'height':900}); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    def route(r):
        fs.append(json.loads(r.request.post_data or '{}'))
        r.fulfill(status=200,content_type='application/json',body='{"success":"true"}')
    ctx.route('https://formsubmit.co/**',route)
    api=[]
    pg.on('response',lambda r: api.append((r.status,r.url.split('/')[-1],r.request.method)) if 'woodshole-landscape-api' in r.url and r.request.method=='POST' else None)
    # contact form
    pg.goto(base+'contact.html',wait_until='networkidle')
    pg.fill('form[data-contact] [name=name]','ZZ TEST Contact'); pg.fill('form[data-contact] [name=email]','zz-test-contact@example.com')
    pg.fill('form[data-contact] [name=phone]','5085550100'); pg.fill('form[data-contact] [name=message]','Automated end-to-end test. Please ignore.')
    pg.click('form[data-contact] button[type=submit]'); pg.wait_for_selector('.status.ok',timeout=20000)
    print('contact status:',pg.inner_text('.status'))
    pg.screenshot(path='/tmp/whl-contact-ok.png')
    # chat
    pg.goto(base+'index.html',wait_until='networkidle')
    pg.click('.chat-fab'); 
    def typ(v):
        pg.fill('.chat .ctl input',v); pg.press('.chat .ctl input','Enter'); pg.wait_for_timeout(150)
    typ('ZZ TEST Chat'); typ('zz-test-chat@example.com'); typ('5085550101'); typ('1 Test Rd, Woods Hole')
    pg.click('.chat .chip:has-text("Medium")'); pg.click('.chat .chip:has-text("Part sun")'); pg.click('.chat .chip:has-text("Inland")')
    pg.click('.chat .chip:has-text("Design")'); pg.click('.chat .chip:has-text("Mahonia")'); pg.click('.chat .send:has-text("Done")')
    pg.click('.chat .chip:has-text("Flexible")'); typ('Automated test. Ignore.')
    pg.screenshot(path='/tmp/whl-chat-review.png')
    pg.click('.chat .chip:has-text("Send my request")'); pg.wait_for_selector('.bub:has-text("All set")',timeout=20000)
    print('chat done:',pg.locator('.bub.bot').last.inner_text())
    pg.screenshot(path='/tmp/whl-chat-done.png')
    print('api calls',api); print('formsubmit payload keys',[sorted(x.keys()) for x in fs]); print('errors',errs)
    b.close()
