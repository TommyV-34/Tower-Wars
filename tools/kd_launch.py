"""Ortak tarayıcı açıcı: önce Playwright Chromium, sonra Edge, sonra Chrome."""
async def launch(p, args=None):
    args = args or ["--no-sandbox"]
    last = None
    for kw in (dict(), dict(channel="msedge"), dict(channel="chrome")):
        try:
            return await p.chromium.launch(args=args, **kw)
        except Exception as e:
            last = e
    raise SystemExit("Tarayıcı açılamadı. 'python -m playwright install chromium' çalıştır. Son hata: %s" % last)
