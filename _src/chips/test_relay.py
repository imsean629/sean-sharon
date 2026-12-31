"""직접 연결이 막힌 망(5G 등) 흉내: ICE 후보를 못 쓰게 하고 중계로 붙는지. peerserver.js, mqttserver.js, http.server 필요"""
import asyncio, time
from playwright.async_api import async_playwright
from test import B, swipe
NOICE = "(()=>{const R=window.RTCPeerConnection;window.RTCPeerConnection=function(c){return new R(Object.assign({},c,{iceServers:[],iceTransportPolicy:'relay'}))};window.RTCPeerConnection.prototype=R.prototype;window.RTCPeerConnection.generateCertificate=R.generateCertificate;})()"

async def main():
    ok = True
    def chk(c, m):
        nonlocal ok; ok &= bool(c); print("OK  " if c else "FAIL", m, flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs = []
        async def dev(q, relays="ws://127.0.0.1:1884"):
            ctx = await b.new_context(viewport={"width": 390, "height": 664}); await ctx.add_init_script(NOICE)
            await ctx.route("https://fonts.googleapis.com/**", lambda r, _: r.abort()); g = await ctx.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); g.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
            await g.goto(B + q + "&mqtt=" + relays); return g
        async def up(g): await g.wait_for_function("document.querySelector('#p-conn').textContent==='연결됨'", timeout=40000)
        async def st(g): return await g.evaluate("(()=>{const s=window.__CT.PS();return [s.p.Sean.stack,s.p.Sharon.stack,s.pot]})()")
        async def both(w, m): await sean.wait_for_timeout(900); a, c = await st(sean), await st(sharon); chk(a == w and c == w, f"{m} {a} {c}")
        sean = await dev("Sean&duo=1"); t = time.time(); sharon = await dev("Sharon&duo=1"); await up(sharon)
        chk(True, f"직접 연결 막혀도 중계로 연결 ({time.time()-t:.1f}초)")
        await sharon.click("#p-ctrl .btn:nth-child(1)"); await both([990, 980, 30], "새 핸드")
        await sean.click("#p-play .quick .btn:nth-child(1)"); await swipe(sean, "#p-play .tray", -110); await both([980, 980, 40], "Sean 콜")
        await sharon.click("#p-play .rack button:nth-child(3)"); await swipe(sharon, "#p-play .tray", -110); await both([980, 880, 140], "Sharon 100 베팅")
        await sharon.wait_for_timeout(16000); chk(await sharon.text_content("#p-conn") == "연결됨", "16초 뒤에도 연결 유지")
        await sean.reload(); await sean.wait_for_selector("#p-main:not([hidden])", timeout=20000); await sharon.wait_for_timeout(3000); await up(sharon)
        await sharon.click("#p-play .rack button:nth-child(1)"); await swipe(sharon, "#p-play .tray", -110); await both([980, 870, 150], "Sean 새로고침 후 자동 복구")
        await sharon.reload(); await up(sharon); await both([980, 870, 150], "Sharon 새로고침 후 복구")
        # 첫 번째 중계 서버가 죽어 있어도 두 번째로
        await sharon.context.close(); await sean.context.close()
        R = "ws://127.0.0.1:9,ws://127.0.0.1:1884"; sean = await dev("Sean&duo=1", R); sharon = await dev("Sharon&duo=1", R); await up(sharon); chk(True, "첫 중계 서버가 죽으면 두 번째로 연결")
        # 태블릿 방식도 중계
        await sharon.context.close(); await sean.context.close()
        t = await dev("table"); sharon = await dev("Sharon"); await up(sharon); chk("Sharon 연결됨" in await t.text_content("#t-conn"), "태블릿 방식도 중계로 연결")
        chk(not errs, f"페이지 오류 없음 {errs}"); await b.close()
    print("ALL OK" if ok else "SOME FAILED")
asyncio.run(main())
