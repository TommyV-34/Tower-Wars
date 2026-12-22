"""Gerçek dosya açılışı ve Kül Vadisi'nin hata yolları. python tools/test_acilis.py"""
from test_aktarim import ROOT, PHONE, CLOCK, START, server, sync_playwright


def page(browser, errors):
    pg = browser.new_page(**PHONE)
    pg.on("pageerror", lambda error: errors.append(error.stack))
    return pg


def direct_file(browser):
    errors = []
    pg = page(browser, errors)
    pg.goto((ROOT / "game.html").as_uri())
    message = "Oyunu, klasördeki Oyunu Ac dosyasıyla aç."
    pg.get_by_text(message, exact=True).wait_for()
    pg.mouse.click(420, 190)
    pg.keyboard.press("Space")
    pg.evaluate("location.hash='K7MPRW'")
    pg.wait_for_timeout(1100)
    assert pg.get_by_text(message, exact=True).is_visible()
    assert pg.evaluate("!__kd.S && !document.querySelector('#bot,#sceneCover,#ingo')")
    assert not errors, errors
    pg.close()
    print("file OK", message)


def battle(browser, url, mode):
    errors, blocked = [], []
    pg = page(browser, errors)
    pg.add_init_script(CLOCK)

    def stop(route):
        blocked.append(route.request.url)
        route.abort()

    if mode in ("image", "fallback", "timeout"):
        pg.route("**/doku/city.webp*", stop)
    if mode == "script":
        pg.route("**/duello/volkan.js", stop)
    if mode == "fallback":
        pg.route("**/img/sahne/kul_ufuk.webp*", stop)
    pg.goto(url)
    if mode == "render":
        pg.evaluate("""() => {
            const draw = render;
            render = (...args) => {
                if (D()?.phase === 'play') throw new DOMException('Canvas', 'SecurityError');
                return draw(...args)
            }
        }""")
    if mode == "timeout":
        pg.evaluate("() => {useFallback = () => new Promise(() => {})}")
    pg.evaluate(START, "kul")
    pg.wait_for_function("!sceneLoading && sceneCover.hidden", timeout=45000)
    assert blocked or mode == "render", mode
    if mode in ("image", "script"):
        assert pg.evaluate("sceneFallback && !sceneFailed && imgOk(MIMG.kul)")
        pg.evaluate("fire({ang:S.turn ? Math.PI-.1 : .1, pow:.08})")
        pg.wait_for_function("S.turnNo===2 && !busy()")
    else:
        if mode == "fallback":
            assert any("kul_ufuk" in u for u in blocked)
        assert pg.get_by_role("button", name="Yeniden dene").is_visible()
        assert pg.get_by_role("button", name="Menüye dön").is_visible()
        assert pg.evaluate("sceneFailed && busy() && S.turnNo===1")
        if mode == "fallback":
            pg.unroute("**/doku/city.webp*")
            pg.unroute("**/img/sahne/kul_ufuk.webp*")
            pg.click("#retryScene")
            pg.wait_for_function("sceneReady() && sceneCover.hidden")
            assert pg.evaluate("S.map==='kul' && S.turnNo===1")
        else:
            pg.click("#exitScene")
            pg.wait_for_selector("#bot")
            assert pg.evaluate("!S && !sceneFailed && sceneCover.hidden")
    pg.wait_for_load_state("networkidle")
    assert not errors, (mode, errors)
    print(mode, "OK", pg.evaluate("__kd.sceneStatus()"), "errors", errors)
    pg.close()


if __name__ == "__main__":
    with server() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chromium")
        direct_file(browser)
        for case in ("image", "script", "fallback", "render", "timeout"):
            battle(browser, url, case)
        browser.close()
