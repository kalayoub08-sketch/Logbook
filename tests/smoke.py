"""Smoke test for Gym Logging. Runs the real app in headless Chrome and walks the core flows.
Usage: python3 -m http.server 8765 (from repo root) & python3 tests/smoke.py
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

URL = os.environ.get('APP_URL', 'http://localhost:8765/index.html')
STATE = {"v": 1, "sessions": [], "body": [], "base": [], "onboard": True, "mode": "bodybuilding"}
FAILS = []

def check(ok, what):
    print(('PASS ' if ok else 'FAIL ') + what)
    if not ok: FAILS.append(what)

async def main():
    async with async_playwright() as p:
        kw = {'args': ['--no-sandbox']}
        if os.environ.get('CHROME'): kw['executable_path'] = os.environ['CHROME']
        b = await p.chromium.launch(**kw)
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844})).new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('https://**', lambda r: r.abort())
        await pg.add_init_script("if(!sessionStorage.getItem('init')){sessionStorage.setItem('init','1');localStorage.clear();localStorage.setItem('lb_state_ayoub'," + json.dumps(json.dumps(STATE)) + ")}sessionStorage.setItem('lb_later','1');localStorage.setItem('lb_profile','\"ayoub\"');localStorage.setItem('tt_tour','1')")
        await pg.goto(URL); await pg.wait_for_timeout(1000)

        # navigation
        for sec in ['gym', 'food', 'team', 'gym']:
            await pg.click(f'[data-sec="{sec}"]'); await pg.wait_for_timeout(200)
        await pg.click('#hb'); await pg.wait_for_timeout(250)
        check(await pg.is_visible('#drw'), 'menu drawer opens')
        await pg.evaluate("document.getElementById('drw').click()"); await pg.wait_for_timeout(150)

        # workout: start, one-tap prefilled set, safety confirm, finish
        await pg.click('[data-t="log"]'); await pg.click('#tstart'); await pg.wait_for_timeout(300)
        if not await pg.locator('[data-addrow]').count():
            await pg.click('#addbtn'); await pg.wait_for_timeout(400); await pg.fill('#xq', 'bench press'); await pg.wait_for_timeout(400)
            await pg.locator('#xl [data-xn]').first.click(); await pg.wait_for_timeout(300)
        check(await pg.locator('[data-addrow]').count() > 0, 'workout has an exercise to log')
        await pg.locator('[data-addrow]').first.click(); await pg.wait_for_timeout(150)
        await pg.fill('#w0', '60'); await pg.fill('#r0', '8'); await pg.locator('[data-add]').first.click(); await pg.wait_for_timeout(250)
        await pg.locator('[data-addrow]').first.click(); await pg.wait_for_timeout(150)
        check(await pg.input_value('#w0') == '60', 'next set pre-fills last numbers')
        await pg.locator('[data-add]').first.click(); await pg.wait_for_timeout(250)
        n = await pg.locator('.sr.ok').count(); check(n == 2, f'two sets logged ({n})')
        days = await pg.eval_on_selector_all('#days [data-d]:not(.on)', 'e=>e.map(x=>x.dataset.d)')
        if days:
            await pg.click(f'#days [data-d="{days[0]}"]'); await pg.wait_for_timeout(200)
            check(await pg.is_visible('#sreset'), 'switching day mid-workout asks first')
            await pg.click('#fin [data-fx]'); await pg.wait_for_timeout(150)
            check(await pg.locator('.sr.ok').count() == 2, 'sets kept after Keep my workout')
        await pg.click('#clear'); await pg.wait_for_timeout(150)
        check(await pg.is_visible('#sreset'), 'Clear asks first'); await pg.click('#fin [data-fx]')
        await pg.reload(); await pg.wait_for_timeout(800)
        check(await pg.locator('.sr.ok').count() == 2, 'workout survives reload')
        await pg.click('#finish'); await pg.wait_for_timeout(300); await pg.click('#csave'); await pg.wait_for_timeout(900)
        check(await pg.is_visible('#planyes'), 'changed exercises asks to save as new plan')
        if await pg.is_visible('#planyes'): await pg.click('#planyes'); await pg.wait_for_timeout(300)
        await pg.click('[data-sec="gym"]'); await pg.click('[data-t="hist"]'); await pg.wait_for_timeout(300)
        check(await pg.locator('#hist details').count() == 1, 'finished workout in history')
        await pg.locator('#hist details').first.click(); await pg.locator('[data-sedit]').first.click(); await pg.wait_for_timeout(200)
        await pg.fill('#se_w', '50'); await pg.fill('#se_r', '10'); await pg.click('#se_add'); await pg.wait_for_timeout(300)
        check(await pg.locator('#fin [data-sesdel]').count() == 3, 'can add a missing set to a past workout')
        await pg.click('#fin [data-fx]')

        # food: + button, search, add; Chipotle builder
        await pg.click('[data-sec="food"]'); await pg.wait_for_timeout(300)
        await pg.click('.fab'); await pg.wait_for_timeout(1200)
        await pg.fill('#fq', 'turkey cheddar'); await pg.dispatch_event('#fq', 'input'); await pg.wait_for_timeout(600)
        if await pg.locator('[data-frs="r0"]').count():
            await pg.click('[data-frs="r0"]'); await pg.wait_for_timeout(200); await pg.click('#fadd'); await pg.wait_for_timeout(300)
        check(await pg.locator('[data-fe]').count() >= 1, 'food search and add works')
        await pg.locator('[data-fmadd]').first.click(); await pg.wait_for_timeout(300)
        check(await pg.locator('#fin [data-fa="chip"]').count() == 0, 'restaurant builders removed')
        await pg.click('#fin [data-fx]'); await pg.wait_for_timeout(200)

        # weekly volume map on Progress
        await pg.click('[data-sec="gym"]'); await pg.click('[data-t="prog"]'); await pg.wait_for_timeout(300)
        check(await pg.locator('#wvol .bm').count() == 1, 'weekly volume body map shows')

        # settings + legal
        await pg.click('#hb'); await pg.wait_for_timeout(250)
        await pg.evaluate("document.querySelectorAll('#drin details').forEach(d=>d.open=true)")
        await pg.click('[data-go="set"]'); await pg.wait_for_timeout(300)
        check(await pg.locator('a[href="privacy.html"]').count() >= 1, 'privacy policy linked')

        check(not errs, f'no JavaScript errors {errs[:3]}')
        await b.close()
    print(f"\n{'ALL PASSED' if not FAILS else str(len(FAILS)) + ' FAILED'}")
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
