import sys
from playwright.sync_api import sync_playwright
base=sys.argv[1]; out=sys.argv[2]
pages=['index.html','services.html','plant-guide.html','gallery.html','service-area.html','about.html','contact.html','privacy.html','terms.html','404.html']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for name,vp,mob in (('desktop',{'width':1366,'height':900},False),('mobile',{'width':390,'height':844},True)):
        ctx=b.new_context(viewport=vp,is_mobile=mob,device_scale_factor=2 if mob else 1)
        pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        for f in pages:
            r=pg.goto(base+f,wait_until='networkidle'); 
            ov=pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth")
            print(name,f,r.status,'overflow' if ov else 'ok')
        print(name,'errors:',errs)
        pg.goto(base+'index.html',wait_until='networkidle')
        pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}window.scrollTo(0,0)}"); pg.wait_for_timeout(600)
        pg.screenshot(path=f'{out}/{"screenshot" if name=="desktop" else "screenshot-mobile"}.png',full_page=True)
        ctx.close()
    b.close()
