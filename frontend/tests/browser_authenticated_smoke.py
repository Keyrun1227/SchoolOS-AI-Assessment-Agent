"""Authenticated smoke test for the four user roles; uses a disposable DB and running API."""
from __future__ import annotations
import json, os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
API_URL = os.getenv('SCHOOLOS_TEST_API_URL', 'http://127.0.0.1:8001').rstrip('/')
HTML = (PUBLIC / 'schoolos-dynamic-demo.html').read_text(encoding='utf-8')
BRIDGE = (PUBLIC / 'schoolos-api-bridge.js').read_text(encoding='utf-8')
HTML = HTML.replace('<head>', """<head><base href="http://127.0.0.1:8002/"><script>window.SCHOOLOS_API_BASE="http://127.0.0.1:8002";Object.defineProperty(window,'localStorage',{configurable:true,value:(()=>{const m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>Object.keys(m).forEach(k=>delete m[k])}})()});</script>""", 1)
ACCOUNTS = [
    ('principal', 'principal.demo@schoolos.test', 'Principal-Demo-2026!'),
    ('teacher', 'teacher.demo@schoolos.test', 'Teacher-Demo-2026!'),
    ('student', 'student.demo@schoolos.test', 'Student-Demo-2026!'),
    ('parent', 'parent.demo@schoolos.test', 'Parent-Demo-2026!'),
]

def main():
    api_calls=[]; errors=[]; page_failures=[]; pages=0
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True, executable_path=os.getenv('SCHOOLOS_CHROMIUM_PATH','/usr/bin/chromium'), args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1440,'height':1000})
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type=='error' else None)
        def route_request(route):
            req=route.request
            if req.url.endswith('/schoolos-api-bridge.js'):
                return route.fulfill(status=200,content_type='application/javascript',body=BRIDGE)
            if req.url.startswith('http://127.0.0.1:8002/api/'):
                real_url=API_URL+req.url.split('127.0.0.1:8002',1)[1]
                headers={k:v for k,v in req.headers.items() if k.lower() not in ('host','origin','content-length','connection')}
                try:
                    with urlopen(Request(real_url,data=req.post_data_buffer,headers=headers,method=req.method),timeout=20) as response:
                        body,status,ctype=response.read(),response.status,response.headers.get('content-type','application/json')
                except HTTPError as exc:
                    body,status,ctype=exc.read(),exc.code,exc.headers.get('content-type','application/json')
                except Exception as exc:
                    body,status,ctype=json.dumps({'detail':str(exc)}).encode(),502,'application/json'
                api_calls.append((req.method,req.url.split('127.0.0.1:8002',1)[1],status))
                return route.fulfill(status=status,content_type=ctype,body=body)
            if req.url.startswith('http://127.0.0.1:8002/'):
                return route.fulfill(status=200,content_type='text/html; charset=utf-8',body=HTML)
            return route.fulfill(status=404,body='Not found')
        page.route('**/*',route_request)
        page.set_content(HTML, wait_until='load', timeout=20000)
        page.wait_for_timeout(250)
        for role,email,password in ACCOUNTS:
            try:
                page.wait_for_function("document.getElementById('schoolosLogin') && getComputedStyle(document.getElementById('schoolosLogin')).display !== 'none'", timeout=6000)
            except Exception:
                page_failures.append({'role':role,'page':'login','error':'Login panel did not become visible after prior role sign-out'})
                break
            page.locator('#schoolosLoginEmail').fill(email)
            page.locator('#schoolosLoginPassword').fill(password)
            page.locator('#schoolosLoginForm button[type=submit]').click()
            page.wait_for_function("!document.getElementById('schoolosLogin') || getComputedStyle(document.getElementById('schoolosLogin')).display==='none'",timeout=15000)
            page.wait_for_timeout(250)
            actual=page.evaluate('window.schoolosAuthUser?.role')
            if actual != role:
                page_failures.append({'role':role,'page':'login','error':f'Expected {role}, got {actual}'})
                continue
            try:
                page.wait_for_selector('#schoolosNotificationCenter', timeout=10000)
                if 'Updates & follow-up' not in page.locator('#schoolosNotificationCenter').inner_text():
                    page_failures.append({'role':role,'page':'notifications','error':'Notification center did not render its expected heading'})
            except Exception as exc:
                page_failures.append({'role':role,'page':'notifications','error':str(exc)[:180]})
            if role == 'principal': errors.clear()  # Ignore the intentional unauthenticated startup probe.
            nav=page.locator('#sideNav button').all_inner_texts()
            if not nav:
                page_failures.append({'role':role,'page':'navigation','error':'No navigation items'})
            for i,label in enumerate(nav):
                try:
                    page.locator('#sideNav button').nth(i).evaluate('(el)=>el.click()')
                    page.wait_for_timeout(300)
                    crumb=page.locator('#crumb').inner_text().strip()
                    content=page.locator('#content').inner_text().strip()
                    api_error=page.locator('.schoolos-api-error').count()>0
                    if not crumb or len(content)<30 or api_error:
                        page_failures.append({'role':role,'page':label.strip(),'crumb':crumb,'content_chars':len(content),'api_error':api_error,'content':content[:180]})
                    pages+=1
                except Exception as exc:
                    page_failures.append({'role':role,'page':label.strip(),'error':str(exc)[:200]})
            # Logout before the next account; role switch is intentionally not an authentication mechanism.
            if page.locator('button').filter(has_text='Sign out').count():
                page.locator('button').filter(has_text='Sign out').click()
                try:
                    page.wait_for_function("document.getElementById('schoolosLogin') && getComputedStyle(document.getElementById('schoolosLogin')).display !== 'none'", timeout=6000)
                except Exception:
                    page_failures.append({'role':role,'page':'logout','error':'Login panel did not return after sign out'})
        browser.close()
    print(json.dumps({'roles_attempted':len(ACCOUNTS),'role_pages_checked':pages,'api_calls':len(api_calls),'api_status_counts':{str(code):sum(1 for x in api_calls if x[2]==code) for code in sorted(set(x[2] for x in api_calls))},'page_failures':page_failures,'browser_errors':errors[:30]},indent=2))
    if page_failures or errors:
        raise SystemExit(1)
if __name__=='__main__': main()
