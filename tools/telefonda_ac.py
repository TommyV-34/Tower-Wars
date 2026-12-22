"""Private LAN launcher. No changes to the game files or to Windows networking."""
from datetime import datetime
from io import BytesIO
from ipaddress import ip_interface, ip_network, ip_address
from pathlib import Path
from threading import Lock, Thread
from time import monotonic, sleep
from urllib.parse import urlsplit
import errno
import json
import math
import os
import secrets
import subprocess
import sys
import webbrowser

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # The .bat uses isolated Python.
from oyunu_ac import GameServer, GameFiles, ROOT
from telefon_qr import svg

OUT = ROOT / '.qa/telefon_olcum'
MAPS = ('kul', 'buz', 'kanyon', 'firtina')
STEPS = ('load', 'idle', 'aim', 'rock', 'reaction', 'power', 'shots', 'disaster')
LAN = [ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')]
MAX_BYTES = 16384
ADAPTERS = r"""
$ErrorActionPreference='Stop'
$all = foreach ($a in Get-NetAdapter -Physical) {
    if ($a.Status -ne 'Up' -or $a.Virtual -or !$a.HardwareInterface -or
        $a.InterfaceDescription -match 'virtual|vmware|hyper-v|tunnel|vpn|tap-windows|loopback') {continue}
    $c = Get-NetIPConfiguration -InterfaceIndex $a.ifIndex
    if (!$c.IPv4DefaultGateway) {continue}
    foreach ($ip in $c.IPv4Address) {
        [pscustomobject]@{
            cidr="$($ip.IPAddress)/$($ip.PrefixLength)"
            private=($c.NetProfile.NetworkCategory -eq 'Private')
            wifi=([int]$a.NdisPhysicalMedium -in 1,9)
            metric=[int]$c.NetIPv4Interface.InterfaceMetric
        }
    }
}
ConvertTo-Json -InputObject @($all) -Compress
"""


def home_address():
    raw = subprocess.check_output(['powershell.exe', '-NoProfile', '-NonInteractive',
                                   '-Command', ADAPTERS], timeout=40)
    adapters = json.loads(raw)
    for row in sorted(adapters, key=lambda a: (not a['private'], not a['wifi'], a['metric'])):
        addr = ip_interface(row['cidr'])
        if any(addr.network.subnet_of(network) for network in LAN):
            return addr, row['private']
    raise OSError('Etkin ev ağı bulunamadı. Wi-Fi veya Ethernet bağlantısını kontrol edin.')


def game_page(token):
    # Instrument the in-memory response only. Refuse stale anchors instead of reporting zeros.
    page = (ROOT / 'game.html').read_text('utf8')
    def swap(old, new):
        nonlocal page
        if page.count(old) != 1:
            raise ValueError('Ölçüm noktası bulunamadı: ' + old[:60])
        page = page.replace(old, new)
    swap('<head>', f'<head><base href="/s/{token}/">')
    js = (HERE / 'telefon_olcum.js').read_text('utf8')
    swap('// ================= DATA =================', js)
    swap('ui();queueV();beginWelcome();return', 'ui();phoneBench.ready();queueV();return')
    for anchor, label in [
        (' const trip=travel.remaining=', 'background'),
        (' const M=MAPS[mk];\n c.save();c.lineCap', 'effects'),
        ("  for(const s of[0,1]){const Ps=d.P[s],el=d.el[s];\n   drawFort", 'castles'),
        ("  for(const s of[0,1])if(d.P[s].dome)(d.P[s].dome.k", 'effects'),
        (' if(DEBUG&&d&&d.P&&d.el[0]&&d.el[1])drawDebug', None),
    ]:
        swap(anchor, ' phoneBench.mark(' + json.dumps(label) + ');\n' + anchor)
    return page


def require(condition):
    if not condition:
        raise ValueError('Geçersiz ölçüm')


def number(x):
    return type(x) in (int, float) and math.isfinite(x) and 0 <= x <= 1e9


def text(x, limit=240):
    return type(x) is str and len(x) <= limit


def validate(data):
    require(type(data) is dict)
    if data.get('action') == 'start':
        require(set(data) == {'action','ua','platform','width','height','screenWidth','screenHeight',
                              'dpr','cores','run','version','gentle','autoQuality'})
        require(text(data['ua'], 512) and text(data['platform'], 64))
        require(all(type(data[k]) is bool for k in ('gentle','autoQuality')))
        require(all(number(v) for k,v in data.items()
                    if k not in ('action','ua','platform','gentle','autoQuality')))
        return
    require(set(data) == {'action','map','sections','fallback','audio','errors','webglLosses',
                          'shots','reaction','bigHit','power','contacts','status'})
    require(data['action']=='map' and data['map'] in MAPS)
    require(data['status'] in ('partial','complete','error'))
    require(type(data['fallback']) is bool and type(data['power']) is bool)
    require(text(data['reaction'], 32))
    require(all(number(data[k]) for k in ('webglLosses','shots','bigHit','contacts')))
    errors = data['errors']
    require(type(errors) is list and len(errors)<=12 and all(text(e) for e in errors))
    sound = data['audio']
    require(type(sound) is dict and set(sound)=={'state','effects','music','launches','sampleRate'})
    require(sound['state'] in ('running','suspended','closed','interrupted','unavailable'))
    require(all(number(v) for k,v in sound.items() if k!='state'))
    rows = data['sections']
    require(type(rows) is list and len(rows)<=len(STEPS))
    for row, step in zip(rows, STEPS):
        require(type(row) is dict and set(row)=={'name','durationMs','frames','fps','worst500Fps',
                'over50ms','intervalMs','gameMs','backgroundMs','castlesMs','effectsMs','panelMs',
                'qualityStart','qualityEnd','qualityMin'})
        require(row['name']==step and all(number(v) for k,v in row.items() if k!='name'))
        require(all(row[k] in (0,1,2) for k in ('qualityStart','qualityEnd','qualityMin')))
    if data['status']=='complete':
        require(len(rows)==len(STEPS) and data['shots']==14 and data['contacts']==2
                and data['power'] and data['reaction'] and data['bigHit']>=30)


class Session:
    def __init__(self, peer):
        self.peer, self.size, self.base = peer, 0, 0
        self.doc = None
        self.lock = Lock()
        self.previous = None
        self.audio_path = None
        self.audio_seq = 0
        self.last_start = -100
        self.updated = monotonic()

    def store_audio(self, data):
        require(type(data) is dict and set(data) == {'seq', 'events'})
        require(type(data['seq']) is int and 0 < data['seq'] <= 10**9)
        require(type(data['events']) is list and 1 <= len(data['events']) <= 100)
        for row in data['events']:
            require(type(row) is list and len(row) == 5)
            stamp, name, state, clock, moving = row
            require(type(stamp) is int and 0 <= stamp < 10**14 and text(name, 64))
            require(state in ('running', 'suspended', 'interrupted', 'closed', 'unavailable'))
            require(clock is None or number(clock))
            require(moving is None or type(moving) is bool)
        with self.lock:
            if self.audio_path is None:
                date = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
                self.audio_path = OUT / f'ses-{date}-{secrets.token_hex(3)}.json'
            if data['seq'] > self.audio_seq:
                OUT.mkdir(exist_ok=True, parents=True)
                temp = self.audio_path.with_suffix('.tmp')
                data['columns'] = ['timeMs', 'event', 'state', 'currentTime', 'advanced']
                temp.write_text(json.dumps(data, ensure_ascii=True, indent=2), encoding='utf8')
                os.replace(temp, self.audio_path)
                self.updated = monotonic()
                self.audio_seq = data['seq']
            return self.audio_path.name

    def store(self, data):
        validate(data)
        with self.lock:
            self.updated = monotonic()
            # A lost response may be retried without starting a second report.
            if self.previous == data:
                return self.path.name
            received = data.copy()
            if data.pop('action') == 'start':
                require(self.updated-self.last_start > 2)
                self.last_start = self.updated
                now = datetime.now().astimezone()
                self.path = OUT / (now.strftime('%Y%m%d-%H%M%S-%f')+'-'+secrets.token_hex(3)+'.json')
                self.doc = dict(start=now.isoformat(), device=data, maps=[], complete=False,
                                initialMB=round(self.size/1e6, 4))
                self.index, self.base = 0, self.size
            else:
                require(self.doc and self.index<len(MAPS) and data['map']==MAPS[self.index])
                rows = self.doc['maps']
                data['downloadMB'] = round((self.size-self.base)/1e6, 4)
                data['loadMs'] = data['sections'][0]['durationMs'] if data['sections'] else None
                rows[self.index:] = [data]
                if data['status']=='complete':
                    self.index += 1
                    self.base = self.size
                    self.doc['complete'] = self.index==len(MAPS)
            self.doc['updated'] = datetime.now().astimezone().isoformat()
            OUT.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps(self.doc, ensure_ascii=False, indent=2), encoding='utf8')
            os.replace(temp, self.path)
            self.previous = received
            return self.path.name


class PhoneServer(GameServer):
    def __init__(self, address, network):
        super().__init__(address, PhoneFiles)
        self.host = '%s:%d' % self.server_address
        self.network = network
        self.sessions = {}
        self.panel = secrets.token_hex(16)
        self.panels = 0
        self.panel_lock = Lock()
        self.deadline = None
        self.link = 'http://'+self.host+'/game.html?olcum=1'

    def verify_request(self, request, client_address):
        return ip_address(client_address[0]) in self.network


class PhoneFiles(GameFiles):
    timeout = 15

    def handle(self):
        try:
            super().handle()
        except ConnectionError:
            # A phone may drop an idle keep-alive socket when the tab closes.
            self.close_connection = True

    def reply(self, body='', status=200, mime='text/html; charset=utf-8'):
        content = body.encode('utf8')
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        return BytesIO(content)

    def do_GET(self):
        s = self.server
        if (self.path != '/'+s.panel+'/watch' or self.headers.get('Host') != s.host
                or self.client_address[0] != s.server_address[0]):
            return super().do_GET()
        # The browser holds a connection while the QR tab exists. Background
        # tabs can throttle JS timers, so the server sends the heartbeat.
        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.end_headers()
        with s.panel_lock:
            s.panels += 1
            s.deadline = None
        try:
            while True:
                self.wfile.write(b': open\n\n')
                sleep(1)
        except OSError:
            pass
        finally:
            with s.panel_lock:
                s.panels -= 1
                if not s.panels:
                    s.deadline = monotonic() + 4  # Allow reload / reconnect.

    def send_head(self):
        s = self.server
        self.session = None
        if self.headers.get('Host') != s.host:
            return self.reply(status=404)
        path = urlsplit(self.path).path
        if self.client_address[0] == s.server_address[0]:
            if path == '/':
                page = (HERE / 'telefon_pano.html').read_text('utf8')
                return self.reply(page.replace('@@URL@@',s.link).replace('@@QR@@',svg(s.link))
                                  .replace('@@KEY@@',s.panel))
        if path == '/game.html':
            for key, entry in list(s.sessions.items()):
                if monotonic()-entry.updated>3600:
                    s.sessions.pop(key, None)
            if len(s.sessions)>=64:
                return self.reply(status=429)
            token = secrets.token_hex(16)
            s.sessions[token] = Session(self.client_address[0])
            if self.path == '/game.html?olcum=1':
                body = game_page(token)
            else:
                body = (ROOT/'game.html').read_text('utf8')
            scripts = (HERE/'telefon_ses.js').read_text('utf8').replace('@@KEY@@', token)
            if self.path == '/game.html?fps=1':
                scripts += (HERE/'telefon_fps.js').read_text('utf8')
            return self.reply(body.replace('</body>', '<script>'+scripts+'</script></body>'))
        if path.startswith('/s/'):
            token, _, tail = path[3:].partition('/')
            self.session = s.sessions.get(token)
            if not self.session or self.session.peer!=self.client_address[0]:
                return self.reply(status=404)
            self.path = '/'+tail
        try:
            rel = Path(self.translate_path(self.path)).resolve().relative_to(ROOT)
        except (ValueError, OSError):
            return self.reply(status=404)
        if rel.as_posix()!='game.html' and rel.suffix not in ('.mp3','.woff2','.png','.webp','.json','.js','.css'):
            return self.reply(status=404)
        return super().send_head()

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
            if self.session:
                with self.session.lock:
                    self.session.size += source.tell()
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def do_POST(self):
        s = self.server
        entry = s.sessions.get(self.headers.get('X-Measurement',''))
        if self.path not in ('/sonuc', '/ses') or not entry or entry.peer!=self.client_address[0] or (
                self.headers.get('Host')!=s.host or self.headers.get('Origin')!='http://'+s.host):
            return self.send_error(403)
        if self.headers.get('Transfer-Encoding') or self.headers.get('Content-Type')!='application/json':
            return self.send_error(415)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= MAX_BYTES:
                return self.send_error(413)
            store = entry.store_audio if self.path == '/ses' else entry.store
            name = store(json.loads(self.rfile.read(size).decode('utf8')))
        except (ValueError, TypeError, RecursionError, OverflowError):
            return self.send_error(400)
        except OSError:
            return self.send_error(500)
        self.wfile.write(self.reply(name, mime='text/plain').read())


def main():
    print('Windows izin sorarsa yalnız "Özel ağlar" seçin. Ağ ayarları değiştirilmeyecek.')
    address, private = home_address()
    if not private:
        print('Windows ağı Özel olarak işaretlememiş. Güvenlik duvarı telefonu engelleyebilir.')
    try:
        server = PhoneServer((str(address.ip),8767), address.network)
    except OSError as exc:
        if exc.errno not in (errno.EADDRINUSE, errno.EACCES):
            raise
        server = PhoneServer((str(address.ip),0), address.network)
    with server:
        game_page('check')
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        print('Telefon:',server.link,flush=True)
        print('Ölçüm sırasında bu pencere ve QR sayfası açık kalsın.')
        url = 'http://'+server.host+'/'
        print('QR sayfası:',url,flush=True)
        try:
            webbrowser.open(url)
            while thread.is_alive():
                with server.panel_lock:
                    if server.deadline is not None and monotonic() >= server.deadline:
                        break
                sleep(.5)
        finally:
            server.shutdown()


if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(f'Telefon sunucusu açılamadı. {exc}')
