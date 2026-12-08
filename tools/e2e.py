"""End-to-end test of both forms. The FormSubmit.co network call is intercepted and never sent."""
import sys, json
from playwright.sync_api import sync_playwright
base=sys.argv[1]; fs=[]; real_fs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1280,'height':900}); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    def route(r):
        fs.append(json.loads(r.request.post_data or '{}')); r.fulfill(status=200,content_type='application/json',body='{"success":"true"}')
    ctx.route('https://formsubmit.co/**',route)
    api=[]; pg.on('response',lambda r: api.append((r.status,r.request.method)) if 'woodshole-landscape-api' in r.url and r.request.method=='POST' else None)
    pg.goto(base+'contact.html',wait_until='networkidle')
    # validation
    pg.click('form[data-contact] button[type=submit]'); print('empty submit ->',pg.inner_text('.status'))
    pg.fill('form[data-contact] [name=name]','ZZ TEST Contact'); pg.fill('form[data-contact] [name=email]','zz-test-contact@example.com')
    pg.fill('form[data-contact] [name=phone]','5085550100'); pg.fill('form[data-contact] [name=message]','Automated end-to-end test. Please ignore.')
    pg.click('form[data-contact] button[type=submit]'); pg.wait_for_selector('.status.ok',timeout=20000); print('contact:',pg.inner_text('.status.ok'))
    pg.goto(base+'index.html',wait_until='networkidle'); pg.click('.chat-fab')
    def typ(v):
        pg.wait_for_selector('.chat .ctl input:not(.hp)'); pg.fill('.chat .ctl input:not(.hp)',v); pg.press('.chat .ctl input:not(.hp)','Enter'); pg.wait_for_timeout(450)
    pg.wait_for_selector('.chat .ctl input:not(.hp)')
    pg.press('.chat .ctl input:not(.hp)','Enter'); print('validation msg:',pg.inner_text('.chat .err'))
    typ('ZZ TEST Chat'); typ('bad-email'); print('email validation:',pg.inner_text('.chat .err')); typ('zz-test-chat@example.com'); typ('5085550101'); typ('1 Test Rd, Woods Hole')
    print('progress:',pg.inner_text('.chat .lbl'))
    pg.click('.chat .chip:has-text("Medium")'); pg.click('.chat .chip:has-text("Part sun")'); pg.wait_for_timeout(450)
    pg.click('.chat .lnk:has-text("Back")'); pg.wait_for_timeout(500); print('after back:',pg.inner_text('.chat .lbl'))
    pg.click('.chat .chip:has-text("Mostly sun")'); pg.wait_for_timeout(450); pg.click('.chat .chip:has-text("Inland")'); pg.wait_for_timeout(450)
    pg.click('.chat .chip:has-text("Design")'); pg.click('.chat .chip:has-text("Native")'); pg.click('.chat .send:has-text("Done")'); pg.wait_for_timeout(450)
    pg.click('.chat .chip:has-text("Flexible")'); pg.wait_for_timeout(450); typ('Automated test. Ignore.')
    pg.wait_for_selector('.review'); pg.screenshot(path='/tmp/whl-chat-review.png')
    pg.click('.review div:has-text("Notes") button'); pg.wait_for_timeout(500); typ('Automated test (edited). Ignore.'); pg.wait_for_selector('.review')
    print('review notes:',pg.inner_text('.review div:has-text("Notes") dd'))
    pg.click('.chat .send:has-text("Send my request")'); pg.wait_for_selector('.bub:has-text("All set")',timeout=20000)
    print('chat done:',pg.locator('.bub.bot').last.inner_text()); pg.screenshot(path='/tmp/whl-chat-done.png')
    print('api',api); print('formsubmit (intercepted) payloads:',len(fs),[sorted(k for k in x if not k.startswith('_')) for x in fs][1]); print('errors',errs)
    b.close()
