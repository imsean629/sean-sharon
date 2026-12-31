"""칩 테이블 휴대폰 2대 모드 테스트 — 준비는 test.py와 같음"""
import asyncio
from playwright.async_api import async_playwright
from test import dev, swipe
Q = "&duo=1"

async def main():
    ok = True; log = []
    def chk(c, m):
        nonlocal ok; ok &= bool(c); log.append(("OK  " if c else "FAIL") + " " + m)
    async def st(p): return await p.evaluate("(()=>{const s=window.__CT.PS();return [s.p.Sean.stack,s.p.Sharon.stack,s.pot]})()")
    async def both(want, m):
        await sean.wait_for_timeout(900); a, b2 = await st(sean), await st(sharon); chk(a == want and b2 == want, f"{m} {a} {b2}")
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        # Sharon이 먼저 열어도 됨. Sharon은 시작 화면에서 직접 고름
        sharon = await dev(b, "", 375, 553)
        await sharon.click("#mode [data-m=duo]"); await sharon.click("#who [data-w=Sharon]"); await sharon.fill("#code", "0429")
        await sharon.set_viewport_size({"width": 390, "height": 664}); await sharon.screenshot(path="shot_d_home.png")
        await sharon.click("#go"); await sharon.wait_for_timeout(1500)
        chk("Sean 휴대폰을 찾는 중" in await sharon.text_content("#p-wait"), "Sharon 먼저 열면 대기 안내")
        sean = await dev(b, "Sean" + Q, 390, 664)
        for pg in (sean, sharon): await pg.wait_for_selector("#p-main:not([hidden])", timeout=15000)
        chk(await sean.is_visible(".ph-pot") and await sharon.is_visible(".ph-pot"), "두 폰 모두 가운데 팟 표시")
        await sean.click("#p-ctrl .btn:nth-child(1)"); await both([990, 980, 30], "새 핸드 블라인드")
        await sean.click("#p-play .quick .btn:nth-child(1)"); await swipe(sean, "#p-play .tray", -110); await both([980, 980, 40], "Sean 콜")
        await sharon.click("#p-ctrl .btn:nth-child(1)"); await sharon.wait_for_timeout(300)
        for i in (3, 3, 2): await sharon.click(f"#p-play .rack button:nth-child({i})")
        await sharon.screenshot(path="shot_d_tray.png")
        await swipe(sharon, "#p-play .tray", -110); await both([980, 730, 290], "Sharon 다음 카드 + 250 베팅")
        await sean.wait_for_timeout(1500); await sean.screenshot(path="shot_d_sean.png")
        await sean.click("#p-play .quick .btn:nth-child(1)"); await swipe(sean, "#p-play .tray", -110); await both([730, 730, 540], "Sean 콜 250")
        await sharon.click("#p-ctrl .btn:nth-child(2)"); await sharon.wait_for_timeout(200); await sharon.screenshot(path="shot_d_win.png")
        await sharon.click("#ws-Sharon"); await both([730, 1270, 0], "Sharon 폰에서 Sharon 승")
        await sharon.click("#p-ctrl .btn:last-child"); await both([730, 730, 540], "Sharon 폰에서 되돌리기")
        await sean.click("#p-ctrl .btn:nth-child(2)"); await sean.click("#ws-split"); await both([1000, 1000, 0], "찹")
        await sharon.click("#p-ctrl .btn:nth-child(1)"); await both([980, 990, 30], "Sharon 폰에서 새 핸드")
        await sharon.click("#p-play .quick .btn:nth-child(4)"); await both([1010, 990, 0], "Sharon 폴드")
        await sharon.click("#p-set"); chk(not await sharon.is_visible("#o-local"), "태블릿 전용 설정 숨김")
        await sharon.fill("#o-sb", "50"); await sharon.fill("#o-bb", "100"); await sharon.click("#o-ok")
        await sean.click("#p-ctrl .btn:nth-child(1)"); await both([960, 890, 150], "Sharon이 바꾼 블라인드 50/100 적용")
        await sharon.reload(); await sharon.click("#go"); await sharon.wait_for_selector("#p-main:not([hidden])", timeout=15000); await both([960, 890, 150], "Sharon 새로고침 후 재연결")
        await sean.reload(); await sean.wait_for_selector("#p-main:not([hidden])", timeout=20000)
        await sharon.wait_for_function("document.querySelector('#p-conn').textContent==='연결됨'", timeout=30000); await both([960, 890, 150], "Sean 새로고침해도 칩 유지·재연결")
        await sharon.click("#p-play .rack button:nth-child(3)"); await swipe(sharon, "#p-play .tray", -110); await both([960, 790, 250], "재연결 후 베팅")
        # 끊긴 동안 베팅하면 칩이 받침으로 돌아와야 함
        url = sean.url; await sean.goto("about:blank"); await sharon.wait_for_function("document.querySelector('#p-conn').textContent!=='연결됨'", timeout=30000)
        await sharon.click("#p-play .rack button:nth-child(3)"); await swipe(sharon, "#p-play .tray", -110)
        chk(await sharon.text_content("#p-play .tray .amt") == "100" and (await st(sharon))[1] == 790, "끊긴 동안 베팅은 받침으로 되돌아옴")
        await sean.goto(url); await sean.wait_for_selector("#p-main:not([hidden])", timeout=20000)
        await sharon.wait_for_function("document.querySelector('#p-conn').textContent==='연결됨'", timeout=30000); await both([960, 790, 250], "Sean 폰 복귀")
        # 이름 겹침
        d1 = await dev(b, "Sean", 390, 664); await d1.wait_for_function("document.querySelector('#p-wait').textContent.includes('이미 쓰고')", timeout=15000); chk(True, "태블릿 방식으로 Sean 중복 접속 안내")
        d2 = await dev(b, "Sean" + Q, 390, 664); await d2.wait_for_function("document.querySelector('#p-wait').textContent.includes('이미 열려')", timeout=20000); chk(True, "두 폰 다 Sean이면 안내")
        await both([960, 790, 250], "중복 접속이 판을 안 건드림")
        # 화면 크기별 넘침
        for w, h in ((390, 664), (375, 553), (430, 740), (360, 640)):
            await sean.set_viewport_size({"width": w, "height": h}); await sean.wait_for_timeout(200)
            bot = await sean.evaluate("document.querySelector('#p-ctrl').getBoundingClientRect().bottom")
            ov = await sean.evaluate("(()=>{const a=[...document.querySelector('#p-main').children].filter(e=>e.offsetHeight).map(e=>e.getBoundingClientRect());return a.some((r,i)=>i&&r.top<a[i-1].bottom-1)})()")
            chk(bot <= h and not ov, f"{w}x{h} 화면에 다 들어옴 (아래 {bot:.0f})")
            await sean.screenshot(path=f"shot_d_{w}x{h}.png")
        errs = sean.errs + sharon.errs + d1.errs + d2.errs; chk(not errs, f"페이지 오류 없음 {errs}")
        await b.close()
    print("\n".join(log)); print("ALL OK" if ok else "SOME FAILED")

asyncio.run(main())
