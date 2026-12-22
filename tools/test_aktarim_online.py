"""Two independent devices, a local broker, real shots and a mid-event reload."""
import socket
import subprocess
from test_aktarim import ROOT, PHONE, CLOCK, server, sync_playwright


def test_match(browser, url, port):
    errors = []
    pages = [browser.new_page(**PHONE) for _ in range(2)]
    for player, page in enumerate(pages):
        page.on('pageerror', lambda e: errors.append(e.stack))
        page.add_init_script(CLOCK + f"""
         localStorage['kd-name']='Oyuncu {player}';
         window.KD_MQTT_URLS=['ws://127.0.0.1:{port}/mqtt'];
        """)
    a, b = pages
    a.goto(url)
    a.click('#friend')
    a.click('#host')
    code = a.inner_text('.code')
    b.goto(url + '#' + code)
    b.click('#go')
    for page in pages:
        page.click('#ready36')
    for i, school in enumerate(['fire', 'earth']):
        for page in pages:
            page.wait_for_function('n=>window.__kd?.NET.log.length===n', arg=i+1)
        player = pages[a.evaluate('__kd.S.picker')]
        player.click(f'[data-e="{school}"]')
        player.click('#esec')
    for page in pages:
        page.wait_for_function('S?.phase==="play"&&!busy()')
        page.evaluate("document.querySelector('#ingo')?.click()")
        assert page.evaluate('sceneReady()')

    def equal():
        assert not errors, errors
        assert a.evaluate('__kd.S') == b.evaluate('__kd.S')

    def ready(turn):
        for page in pages:
            page.wait_for_function('n=>S?.turnNo===n&&!busy()', arg=turn)
        equal()

    def shoot():
        p = pages[a.evaluate('S.turn')]
        assert p.evaluate("()=>{fire({ang:S.turn?Math.PI-.1:.1,pow:.08});return !!flying}")

    print('Map', a.evaluate('S.map'))
    for n in range(1, 15):
        ready(n)
        shoot()
    for page in pages:
        page.wait_for_function('disaster && disaster.started')
    equal()
    print('Event equal', a.evaluate('[S.turnNo,S.liveHit,roomLoad().event]'))
    assert b.evaluate('roomLoad().event===NET.log.length && !!disaster')
    b.reload()
    b.click('#go')
    b.wait_for_function('disaster && disaster.started')
    equal()
    ready(15)
    for page in pages:
        assert page.evaluate('D().P.every((p,i)=>p.castle===S.P[i].castle)')
    shoot()
    ready(16)
    print('Reload and next shot equal', a.evaluate('[S.turnNo,NET.log.length]'), errors)


if __name__ == '__main__':
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    with server() as url, sync_playwright() as pw:
        broker = subprocess.Popen(['node', 'broker.js', str(port)], cwd=ROOT/'tools/broker')
        try:
            browser = pw.chromium.launch(channel='chromium')
            test_match(browser, url, port)
            browser.close()
        finally:
            broker.terminate()
            broker.wait()

