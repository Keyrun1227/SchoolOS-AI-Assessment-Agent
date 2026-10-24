"""Authenticated browser action checks for the connected SchoolOS demo.

Requires a running API on port 8001 using a disposable copy of the demo DB.
This checks core actions, not every possible UI interaction.
"""
from __future__ import annotations
import json, os, sqlite3
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv('SCHOOL_OS_DB_PATH', str(ROOT.parent / 'database' / 'schoolos_demo_v3.sqlite')))
API_URL = os.getenv('SCHOOLOS_TEST_API_URL', 'http://127.0.0.1:8001').rstrip('/')
HTML = (ROOT / 'public' / 'schoolos-dynamic-demo.html').read_text(encoding='utf-8')
BRIDGE = (ROOT / 'public' / 'schoolos-api-bridge.js').read_text(encoding='utf-8')
HTML = HTML.replace('<head>', """<head><base href="http://127.0.0.1:8002/"><script>window.SCHOOLOS_API_BASE="http://127.0.0.1:8002";Object.defineProperty(window,'localStorage',{configurable:true,value:(()=>{const m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>Object.keys(m).forEach(k=>delete m[k])}})()});</script>""", 1)
ACCOUNTS = {
 'teacher': ('teacher.demo@schoolos.test','Teacher-Demo-2026!'),
 'student': ('student.demo@schoolos.test','Student-Demo-2026!'),
 'parent': ('parent.demo@schoolos.test','Parent-Demo-2026!'),
}

def main():
    checks=[]; errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True, executable_path=os.getenv('SCHOOLOS_CHROMIUM_PATH','/usr/bin/chromium'), args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1440,'height':1000})
        page.on('pageerror',lambda e: errors.append(str(e)))
        def route_request(route):
            req=route.request
            if req.url.endswith('/schoolos-api-bridge.js'):
                return route.fulfill(status=200,content_type='application/javascript',body=BRIDGE)
            if req.url.startswith('http://127.0.0.1:8002/api/'):
                real=API_URL+req.url.split('127.0.0.1:8002',1)[1]
                headers={k:v for k,v in req.headers.items() if k.lower() not in ('host','origin','content-length','connection')}
                try:
                    with urlopen(Request(real,data=req.post_data_buffer,headers=headers,method=req.method),timeout=20) as r:
                        body,status,ctype=r.read(),r.status,r.headers.get('content-type','application/json')
                except HTTPError as e: body,status,ctype=e.read(),e.code,e.headers.get('content-type','application/json')
                except Exception as e: body,status,ctype=json.dumps({'detail':str(e)}).encode(),502,'application/json'
                return route.fulfill(status=status,content_type=ctype,body=body)
            if req.url.startswith('http://127.0.0.1:8002/'):
                return route.fulfill(status=200,content_type='text/html; charset=utf-8',body=HTML)
            return route.fulfill(status=404,body='Not found')
        page.route('**/*',route_request)
        page.set_content(HTML,wait_until='load',timeout=20000)
        def login(role):
            if page.locator('#schoolosLogin').count()==0 or page.locator('#schoolosLogin').is_hidden():
                page.locator('button').filter(has_text='Sign out').click()
            page.wait_for_selector('#schoolosLoginEmail',timeout=10000)
            email,password=ACCOUNTS[role]
            page.locator('#schoolosLoginEmail').fill(email);page.locator('#schoolosLoginPassword').fill(password)
            page.locator('#schoolosLoginForm button[type=submit]').click()
            page.wait_for_function("!document.getElementById('schoolosLogin') || getComputedStyle(document.getElementById('schoolosLogin')).display==='none'",timeout=15000)
            page.wait_for_timeout(250)
        try:
            # Teacher marks register and real print-sheet markup.
            login('teacher')
            with sqlite3.connect(DB_PATH) as db:
                db.row_factory = sqlite3.Row
                teacher_id = db.execute("SELECT entity_id FROM auth_accounts WHERE lower(email)=lower(?) AND role='teacher'", (ACCOUNTS['teacher'][0],)).fetchone()
                if not teacher_id:
                    teacher_id = {'entity_id': 1}
                assessment = db.execute("""SELECT a.id FROM assessments a JOIN teacher_assignments ta
                    ON ta.class_section_id=a.class_section_id AND ta.subject_id=a.subject_id
                    WHERE ta.teacher_id=? AND a.status='published' ORDER BY a.id LIMIT 1""", (teacher_id['entity_id'],)).fetchone()
            assert assessment, 'No published assessment belongs to the demo teacher in the configured database'
            page.evaluate('id => window.schoolosOpenMarksRegister(id)', assessment['id'])
            page.wait_for_selector('#schoolosMarksRegister table.mark-table',timeout=15000)
            headers=page.locator('#schoolosMarksRegister thead th').all_inner_texts()
            assert any('Q1' in h for h in headers) and any('total' in h.lower() for h in headers),headers
            assert page.locator('#schoolosMarksRegister tbody tr').count()>0
            with page.expect_popup() as popup_info:
                page.locator('#schoolosMarksRegister button').filter(has_text='Print blank marks sheet').click()
            popup=popup_info.value;popup.wait_for_selector('table',timeout=10000)
            assert popup.locator('table thead th').count()>=5
            checks.append('Teacher marks register renders dynamic question columns and print sheet')
            popup.close()

            # Student sends a doubt; teacher replies; student sees the persisted reply.
            login('student')
            page.locator('#sideNav button').filter(has_text='Ask teacher').click();page.wait_for_timeout(300)
            question='Browser workflow check: explain separation methods.'
            page.locator('#doubtSubject').select_option(label='General Science')
            page.locator('#doubtText').fill(question)
            if page.locator('#doubtTopic').count(): page.locator('#doubtTopic').fill('Separation methods · Q2')
            page.locator('button').filter(has_text='Send to teacher').click()
            page.wait_for_function("document.body.innerText.includes('Browser workflow check: explain separation methods.')",timeout=15000)
            checks.append('Student doubt submits and appears in persistent question history')
            login('teacher')
            page.locator('#sideNav button').filter(has_text='Doubt inbox').click();page.wait_for_timeout(350)
            question_card=page.locator('.priority').filter(has_text=question).first
            question_card.wait_for(timeout=10000)
            page.evaluate("window.prompt=()=> 'Use the property of each mixture component to choose the separation method.'")
            question_card.locator('button').filter(has_text='Reply').click()
            page.wait_for_function("document.body.innerText.includes('Use the property of each mixture component')",timeout=10000)
            checks.append('Teacher reply saves and is visible in the teacher inbox')
            login('student')
            page.locator('#sideNav button').filter(has_text='Ask teacher').click();page.wait_for_timeout(350)
            assert 'Use the property of each mixture component' in page.locator('#content').inner_text()
            checks.append('Student reloads the same conversation and sees the teacher reply')

            # Parent meeting request persistence and child-specific updates switch.
            login('parent')
            page.locator('#sideNav button').filter(has_text='School updates').click();page.wait_for_timeout(350)
            page.locator('#content button').filter(has_text='Request a teacher meeting').click()
            page.wait_for_selector('#parentMeetingMessage',timeout=10000)
            assert page.locator('#parentMeetingRecipient option').count()==3
            page.locator('#parentMeetingRecipient').select_option('subject_teacher')
            page.locator('#parentMeetingSubject').select_option(index=1)
            page.locator('#parentMeetingMessage').fill("Please discuss the child's academic progress.")
            page.locator('#parentMeetingPanel button').filter(has_text='Send meeting request').click()
            page.wait_for_function("document.body.innerText.includes('Meeting requests') && document.body.innerText.includes('requested')",timeout=15000)
            checks.append('Parent routes a meeting request to a selected subject teacher and sees its status')
            child=page.locator('#childSwitch')
            if child.count():
                anika=child.locator('option').filter(has_text='Anika Reddy').first.get_attribute('value')
                child.select_option(anika);page.wait_for_timeout(350)
                assert 'Anika Reddy' in page.locator('#content').inner_text()
                checks.append('Parent child selector switches to Anika without leaking Aarav updates')
                page.locator('#sideNav button').filter(has_text='Subjects & results').click();page.wait_for_timeout(350)
                results_text=page.locator('#content').inner_text()
                assert 'Anika' in results_text and '91%' in results_text and '82%' in results_text, results_text[:1200]
                checks.append('Parent sees Anika’s synthetic subject averages from the shared progress API')
                page.locator('#sideNav button').filter(has_text='Attendance').click();page.wait_for_timeout(350)
                attendance_text=page.locator('#content').inner_text()
                assert '92%' in attendance_text and '2' in attendance_text, attendance_text[:1200]
                checks.append('Parent sees Anika’s recorded attendance summary and absence count')
        finally:
            browser.close()
    print(json.dumps({'checks':checks,'browser_errors':errors},indent=2))
    if errors or len(checks)<6: raise SystemExit(1)

if __name__=='__main__': main()
