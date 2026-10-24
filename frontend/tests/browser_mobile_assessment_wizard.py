"""Mobile-first assessment wizard acceptance for v0.10.5.
Requires test API on port 8001 and Chromium. Uses a disposable local DB.
"""
from __future__ import annotations
import json, os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'public'/'schoolos-dynamic-demo.html').read_text(encoding='utf-8')
BRIDGE=(ROOT/'public'/'schoolos-api-bridge.js').read_text(encoding='utf-8')
HTML=HTML.replace('<head>', '''<head><base href="http://127.0.0.1:8002/"><script>window.SCHOOLOS_API_BASE="http://127.0.0.1:8002";Object.defineProperty(window,'localStorage',{configurable:true,value:(()=>{const m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>Object.keys(m).forEach(k=>delete m[k])}})()});</script>''',1)
API_URL=os.getenv('SCHOOL_OS_TEST_API_URL','http://127.0.0.1:8001').rstrip('/')
def main():
    errors=[]; result={}; marks_upload_override={}
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv('SCHOOLOS_CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
        page.set_default_timeout(6000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        def route_request(route):
            req=route.request
            if req.url.endswith('/schoolos-api-bridge.js'):
                return route.fulfill(status=200,content_type='application/javascript',body=BRIDGE)
            if req.url.startswith('http://127.0.0.1:8002/api/'):
                real=API_URL+req.url.split('127.0.0.1:8002',1)[1]
                headers={k:v for k,v in req.headers.items() if k.lower() not in ('host','origin','content-length','connection')}
                body=req.post_data_buffer
                if '/marks-sheet/preview' in req.url and marks_upload_override.get('path'):
                    boundary='----SchoolOSBrowserTestBoundary'
                    file_bytes=Path(marks_upload_override['path']).read_bytes()
                    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="filled-marks.xlsx"\r\nContent-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n'.encode()+file_bytes+f'\r\n--{boundary}--\r\n'.encode())
                    headers['content-type']=f'multipart/form-data; boundary={boundary}'
                try:
                    with urlopen(Request(real,data=body,headers=headers,method=req.method),timeout=30) as response:
                        body,status,ctype=response.read(),response.status,response.headers.get('content-type','application/json')
                except HTTPError as exc: body,status,ctype=exc.read(),exc.code,exc.headers.get('content-type','application/json')
                except Exception as exc: body,status,ctype=json.dumps({'detail':str(exc)}).encode(),502,'application/json'
                return route.fulfill(status=status,content_type=ctype,body=body)
            if req.url.startswith('http://127.0.0.1:8002/'):
                return route.fulfill(status=200,content_type='text/html; charset=utf-8',body=HTML)
            return route.fulfill(status=404,body='Not found')
        page.route('**/*',route_request)
        page.set_content(HTML,wait_until='load',timeout=30000)
        page.wait_for_selector('#schoolosLoginEmail',timeout=15000)
        page.locator('#schoolosLoginEmail').fill('teacher.demo@schoolos.test')
        page.locator('#schoolosLoginPassword').fill('Teacher-Demo-2026!')
        page.locator('#schoolosLoginForm button[type=submit]').click()
        page.wait_for_timeout(500)
        page.locator('#mobileNav button').filter(has_text='Assessments').first.click()
        page.wait_for_timeout(300)
        page.get_by_role('button',name='＋ Create Science assessment').click()
        page.wait_for_selector('#schoolosWizardPanels',timeout=15000)
        page.wait_for_selector('#assCurriculumSelector',state='attached',timeout=15000)
        # Only one panel is visible at a time, and no unbounded long chapter list is expanded.
        assert page.locator('.schoolos-wizard-panel:visible').count()==1
        assert page.locator('.ass-curriculum-chapter').count()==0 or page.locator('.ass-curriculum-chapter[open]').count()<=1
        # Empty assessment name is caught before advancing.
        page.locator('#assName').fill('')
        page.locator('.schoolos-step-next:visible').click()
        assert 'Enter an assessment name' in page.locator('#schoolosAssessmentValidation').inner_text()
        page.locator('#assName').fill('Mobile Wizard Test — Science')
        assert page.locator('#assPurpose').count()==0, 'The redundant Exam purpose field must not be shown'
        before_suggestion=page.locator('#assBlueprintSummary').inner_text()
        page.locator('#assType').select_option(label='Chapter test')
        page.wait_for_timeout(100)
        after_suggestion=page.locator('#assBlueprintSummary').inner_text()
        assert before_suggestion!=after_suggestion, f'Expected assessment type to update suggested pattern: {before_suggestion} / {after_suggestion}'
        page.locator('#assDate').fill('2026-10-24')
        assert page.locator('input[name=source]').count()==1
        assert page.locator('input[name=source][value=generate]').count()==1
        assert page.locator('#schoolosAssessmentFile').count()==0, 'Existing-paper upload must be removed from Assessment Studio'
        assert page.get_by_text('Upload Existing Paper', exact=True).count()==0
        # Board belongs to Step 1; changing it refreshes curriculum filters.
        page.locator('#assBoard').select_option(label='Telangana SCERT')
        page.wait_for_timeout(300)
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='2'
        panel=page.locator('#assCurriculumSelector').inner_text()
        assert 'preview' in panel.lower() or 'verified topics' in panel.lower(), panel[:500]
        # Syllabus data is searchable and chapter rows are collapsed/expandable.
        panel=page.locator('#assCurriculumSelector').inner_text()
        assert 'preview' in panel.lower() or 'verified topics' in panel.lower(), panel[:500]
        chapters=page.locator('.ass-curriculum-chapter')
        assert chapters.count()>0, 'Expected preview chapters for Telangana filter'
        # Select the agreed Class 8 Science chapters using search-first selection.
        for chapter_name in ['Force','Friction','Synthetic Fibres and Plastics']:
            page.locator('#assCurriculumSearch').fill(chapter_name)
            matching=page.locator('.ass-curriculum-chapter:visible')
            assert matching.count()>=1, f'Expected chapter search result for {chapter_name}'
            target=matching.filter(has=page.locator('.ass-chapter-name').filter(has_text=chapter_name)).first
            target.locator('[data-select-chapter]').click()
        selected_count=page.locator('[data-curriculum-topic]:checked').count()
        assert selected_count>=3, f'Expected selected topics across the three target chapters, got {selected_count}'
        assert page.locator('#assSelectedCurriculumChips').inner_text().strip() not in ('','No chapters or topics selected yet.')
        # Search retains checked selections and narrows visible chapters.
        page.locator('#assCurriculumSearch').fill('Force')
        assert page.locator('[data-curriculum-topic]:checked').count()==selected_count
        # A full in-app render while on Step 2 must restore the one draft and the active step.
        page.evaluate('window.render()')
        page.wait_for_selector('#schoolosWizardPanels',timeout=10000)
        page.wait_for_timeout(400)
        assert page.locator('.schoolos-wizard-panel:visible').count()==1
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='2'
        assert page.locator('[data-curriculum-topic]:checked').count()==selected_count
        assert page.locator('#assName').input_value()=='Mobile Wizard Test — Science'
        # Back and Continue preserve the chosen board, source and selected topic IDs.
        page.locator('.schoolos-step-back:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='1'
        assert page.locator('#assBoard').input_value()=='Telangana State Board'
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='2'
        assert page.locator('[data-curriculum-topic]:checked').count()==selected_count
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='3'
        assert page.locator('input[name=assPatternMode]').count()==2
        # Custom mode allows direct edits and live total recalculation.
        page.locator('input[name=assPatternMode][value=custom]').check()
        # Changing to a standard type after editing asks before replacing the custom pattern.
        page.locator('.schoolos-step-back:visible').click()
        page.locator('.schoolos-step-back:visible').click()
        page.once('dialog',lambda dialog: dialog.dismiss())
        page.locator('#assType').select_option(label='Unit test')
        assert page.locator('#assType').input_value()=='Chapter test'
        assert page.locator('input[name=assPatternMode][value=custom]').is_checked()
        page.locator('.schoolos-step-next:visible').click()
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='3'
        custom_before=page.locator('#assBlueprintSummary').inner_text()
        page.locator('.ass-bp-count').first.fill('9')
        custom_after=page.locator('#assBlueprintSummary').inner_text()
        assert custom_before!=custom_after, f'Custom blueprint did not recalculate: {custom_before} / {custom_after}'
        assert page.locator('#assMarks').is_editable(), 'Custom pattern should allow teacher-defined target marks'
        blueprint_total=page.locator('.ass-blueprint-row').evaluate_all('(rows)=>rows.reduce((s,r)=>s+Number(r.querySelector(".ass-bp-count").value)*Number(r.querySelector(".ass-bp-marks").value),0)')
        page.locator('#assMarks').fill(str(blueprint_total))
        # Invalid difficulty must block progression from Step 3.
        page.locator('#assEasyPct').fill('50');page.locator('#assMediumPct').fill('30');page.locator('#assHardPct').fill('10')
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='3'
        assert 'total exactly 100' in page.locator('#schoolosAssessmentValidation').inner_text().lower()
        page.locator('#assEasyPct').fill('30');page.locator('#assMediumPct').fill('50');page.locator('#assHardPct').fill('20')
        # Return to setup, switch to the agreed Unit Test pattern, and ensure the blueprint is exact.
        page.locator('.schoolos-step-back:visible').click()
        page.locator('.schoolos-step-back:visible').click()
        page.once('dialog',lambda dialog: dialog.accept())
        page.locator('#assType').select_option(label='Unit test')
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('[data-curriculum-topic]:checked').count()==selected_count
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='3'
        page.locator('#assDuration').select_option(label='40')
        assert page.locator('#assBlueprintSummary').inner_text().startswith('10 questions · 20 marks')
        pattern=page.locator('.ass-blueprint-row').evaluate_all('(rows)=>rows.map(r=>[r.querySelector(".ass-bp-type").value,Number(r.querySelector(".ass-bp-count").value),Number(r.querySelector(".ass-bp-marks").value)])')
        assert pattern==[['multiple choice',5,1],['short answer',3,2],['long answer',1,4],['structured response',1,5]],pattern
        page.locator('.schoolos-step-next:visible').click()
        assert page.locator('.schoolos-wizard-panel:visible').get_attribute('data-wizard-step')=='4'
        page.locator('.schoolos-final-action').click()
        page.wait_for_timeout(1200)
        if page.locator('#schoolosGeneratedPaper').count()==0: raise AssertionError('Paper generation failed: '+(page.locator('#toast').inner_text() if page.locator('#toast').count() else page.locator('#schoolosAssessmentValidation').inner_text()))
        page.wait_for_selector('#schoolosGeneratedPaper',timeout=20000)
        generated=page.locator('#schoolosGeneratedPaper').inner_text()
        assert 'local-template' in generated or 'gemini' in generated.lower() or 'openai' in generated.lower(),generated[:500]
        generated_data=page.evaluate('window.__schoolosGeneratedPaper')
        paper=generated_data['paper'];questions=paper['questions']
        assert len(questions)==10 and abs(sum(float(q['marks']) for q in questions)-20)<0.01
        assert [sum(1 for q in questions if q['type']==kind) for kind in ('multiple choice','short answer','long answer','structured response')]==[5,3,1,1]
        assert all(q.get('answer_key') and q.get('marking_rubric') for q in questions)
        if generated_data.get('provider')=='local-template':
            selected_ids=set(page.evaluate('window.__schoolosSelectedCurriculumTopicIds'))
            assert all(q.get('curriculum_topic_id') in selected_ids for q in questions), 'Fallback should attach selected stable curriculum topic IDs when scope records exist'
        page.get_by_role('button',name='Review and edit draft').click()
        page.wait_for_selector('#schoolosAssessmentReview',timeout=20000)
        assert 'Review assessment' in page.locator('#schoolosAssessmentReview').inner_text() and page.locator('#schoolosAssessmentReview textarea[id^=questionPrompt]').count()>0
        assert page.locator('#schoolosAssessmentReview').get_by_role('button',name='Print teacher key & rubric').count()==1
        assert page.locator('#schoolosAssessmentReview').get_by_role('button',name='Print answer sheet').count()==1
        mcq_options_visibility=page.locator('#schoolosAssessmentReview .question').evaluate_all('(rows)=>rows.every(row=>{const type=row.querySelector("input[id^=questionType]")?.value||"";const options=row.querySelector("textarea[id^=questionOptions]");return /multiple|^mcq/i.test(type)?!!options:!options;})')
        assert mcq_options_visibility, 'Only multiple-choice questions should display answer options'
        result['shared_review']='passed: generated draft converts into shared editable review with answer-key/rubric/response-sheet print actions and MCQ-only options'
        result['mobile_wizard']='passed: one panel visible, required fields validated'
        result['curriculum']='passed: Telangana filter, search-selected Force/Friction/Synthetic Fibres chapters, collapsed topics and Back/Continue state retained'
        result['pattern']='passed: editable school suggestion, custom target marks, live blueprint totals, type-change confirmation and difficulty validation'
        result['generation']='passed: invalid difficulty blocked; valid scope/blueprint creates review draft'
        # The simplified flow has no existing-paper upload path. Save the reviewed question edits in one batch,
        # create/publish once, then download/fill/upload the assessment-specific marks workbook.
        assert page.get_by_role('button',name='Save all changes').count()==1
        assert page.get_by_role('button',name='Create Assessment').count()==1
        assert page.get_by_role('button',name='Save question version').count()==0
        assert page.get_by_role('button',name='Save topic mapping').count()==0
        first_prompt=page.locator('#schoolosAssessmentReview textarea[id^=questionPrompt]').first
        edited_text=first_prompt.input_value()+' (teacher edit)'
        first_prompt.fill(edited_text)
        page.get_by_role('button',name='Save all changes').click()
        page.wait_for_timeout(250)
        assert page.locator('#schoolosAssessmentReview textarea[id^=questionPrompt]').first.input_value()==edited_text
        page.get_by_role('button',name='Create Assessment').click()
        page.wait_for_timeout(1200)
        if page.locator('#schoolosMarksRegister').count()==0: raise AssertionError('Create Assessment failed: '+(page.locator('#toast').inner_text() if page.locator('#toast').count() else 'no toast'))
        page.wait_for_selector('#schoolosMarksRegister',timeout=20000)
        assert page.locator('#schoolosMarksRegister').get_by_role('button',name='Download Excel marks sheet').count()==1
        result['shared_review']='passed: single batch save for question and topic edits, one Create Assessment action, published assessment opens marks register'
        result['paper_upload']='passed: existing-paper upload controls removed from Assessment Studio'
        result['marks_sheet']='starting download/fill/upload round trip'
        from openpyxl import load_workbook
        import tempfile
        with page.expect_download(timeout=15000) as download_info:
            page.get_by_role('button',name='Download Excel marks sheet').click()
        download=download_info.value
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'filled-marks.xlsx'
            download.save_as(str(path))
            wb=load_workbook(path);ws=wb['Marks Entry']
            for row in range(8,ws.max_row+1):
                if not ws.cell(row,1).value:continue
                ws.cell(row,3).value='Present'
                for col in range(4,ws.max_column-1):
                    if '[QID:' in str(ws.cell(7,col).value or ''):ws.cell(row,col).value=0
            wb.save(path);wb.close()
            marks_upload_override['path']=str(path)
            page.locator('#schoolosMarksWorkbookFile').set_input_files(str(path))
            page.get_by_role('button',name='Preview import').click()
            page.wait_for_timeout(250)
            preview=page.locator('#schoolosMarksImportPreview').inner_text()
            assert 'Ready to confirm' in preview, preview[:1000]
            page.once('dialog',lambda dialog: dialog.accept())
            page.get_by_role('button',name='Confirm Marks').click()
            page.wait_for_selector('#schoolosMarksRegister',timeout=15000)
            assert 'Marks register' in page.locator('#schoolosMarksRegister').inner_text()
        result['marks_sheet']='passed: generated workbook download, controlled marks filled, upload preview and explicit Confirm Marks'
        page.wait_for_selector('#schoolosWorkflowResult',timeout=10000)
        page.get_by_role('button',name='Build editable revision plan').click()
        page.wait_for_selector('#schoolosRevisionPlanEditor',timeout=10000)
        plan_text=page.locator('#schoolosRevisionPlanEditor').inner_text()
        assert 'Draft for teacher review' in plan_text and 'Worked example' in plan_text
        page.once('dialog',lambda dialog: dialog.accept())
        page.get_by_role('button',name='Approve and assign').click()
        page.wait_for_timeout(300)
        assert 'approved and assigned' in page.locator('#schoolosRevisionPlanEditor').inner_text().lower()
        result['revision_cycle']='passed: marks confirmation opens evidence-based analysis; teacher generates, reviews and approves a revision plan'
        page.get_by_role('button',name='Review questions and topic mappings').click()
        page.wait_for_selector('#schoolosAssessmentReview',timeout=10000)
        assert page.locator('#schoolosAssessmentReview').get_by_role('button',name='Print student paper').count()==1
        assert page.locator('#schoolosAssessmentReview').get_by_role('button',name='Save all changes').count()==0
        assert page.locator('#schoolosAssessmentReview').get_by_role('button',name='Create Assessment').count()==0
        page.locator('#schoolosAssessmentReview').get_by_role('button',name='Close').click()
        result['reopen_paper']='passed: published assessment can reopen and print its question paper without exposing draft edit/create actions'
        # Verify the established student account ST-0801 sees the persisted result for this same assessment.
        page.get_by_role('button',name='Sign out').click()
        page.wait_for_selector('#schoolosLoginEmail',timeout=10000)
        page.locator('#schoolosLoginEmail').fill('student.demo@schoolos.test')
        page.locator('#schoolosLoginPassword').fill('Student-Demo-2026!')
        page.locator('#schoolosLoginForm button[type=submit]').click()
        page.wait_for_timeout(350)
        page.locator('#mobileNav button').filter(has_text='My progress').first.click()
        page.wait_for_timeout(450)
        student_view=page.locator('#content').inner_text()
        assert 'ST-0801' in student_view, 'Student dashboard must use Aarav Reddy ST-0801 account context'
        assert 'Mobile Wizard Test — Science' in student_view, f'Aarav must see this same persisted assessment result; view={student_view[:1800]}'
        assert '0 / 20' in student_view, 'Student result should reflect confirmed marks from the uploaded sheet'
        result['student_role']='passed: Aarav Reddy ST-0801 sees the same persisted assessment and confirmed 0/20 test marks'
        page.locator('#mobileNav button').filter(has_text='My revision').first.click()
        page.wait_for_timeout(400)
        revision_view=page.locator('#content').inner_text()
        assert 'Revision plan:' in revision_view or 'Force' in revision_view or 'friction' in revision_view.lower(), 'Aarav should see teacher-assigned evidence-based revision topics'
        result['student_revision']="passed: teacher-approved revision task appears in Aarav\'s student revision view"
        result['horizontal_overflow']=page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        assert result['horizontal_overflow'], 'Horizontal overflow on 390px mobile viewport'
        assert not errors,errors
        result['browser_errors']=errors
        print(json.dumps(result,indent=2))
        browser.close()
if __name__=='__main__': main()
