# -*- coding: utf-8 -*-
"""Minimal Chrome DevTools Protocol driver (stdlib only) for testing the exam pages."""
import base64, json, os, socket, struct, subprocess, tempfile, time, urllib.request
from urllib.parse import urlparse


class WS:
    def __init__(self, url):
        u = urlparse(url)
        self.host, self.port = u.hostname, u.port or 80
        self.path = u.path + (('?' + u.query) if u.query else '')
        self.sock = socket.create_connection((self.host, self.port), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        req = ("GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (self.path, self.host, self.port, key))
        self.sock.sendall(req.encode())
        resp = b''
        while b'\r\n\r\n' not in resp:
            resp += self.sock.recv(4096)
        assert b'101' in resp.split(b'\r\n')[0], resp[:300]

    def _rd(self, n):
        buf = b''
        while len(buf) < n:
            c = self.sock.recv(n - len(buf))
            if not c:
                raise IOError('socket closed')
            buf += c
        return buf

    def send(self, text):
        b = text.encode()
        hdr = bytearray([0x81])
        n = len(b)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack('>H', n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack('>Q', n)
        mask = os.urandom(4)
        hdr += mask
        self.sock.sendall(bytes(hdr) + bytes(x ^ mask[i % 4] for i, x in enumerate(b)))

    def _frame(self):
        h = self._rd(2)
        fin = h[0] & 0x80
        masked = h[1] & 0x80
        ln = h[1] & 0x7f
        if ln == 126:
            ln = struct.unpack('>H', self._rd(2))[0]
        elif ln == 127:
            ln = struct.unpack('>Q', self._rd(8))[0]
        if masked:
            m = self._rd(4)
            data = bytes(x ^ m[i % 4] for i, x in enumerate(self._rd(ln)))
        else:
            data = self._rd(ln)
        return fin, data

    def recv(self):
        fin, data = self._frame()
        buf = data
        while not fin:
            fin, data = self._frame()
            buf += data
        return buf.decode('utf-8', 'replace')


class CDP:
    def __init__(self, ws_url):
        self.ws = WS(ws_url)
        self.id = 0
        self.events = []

    def cmd(self, method, params=None):
        self.id += 1
        mid = self.id
        self.ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get('id') == mid:
                if 'error' in msg:
                    raise RuntimeError('%s -> %s' % (method, msg['error']))
                return msg.get('result', {})
            self.events.append(msg)

    def js(self, expr):
        src = json.dumps(expr)
        r = self.cmd('Runtime.evaluate', {
            'expression': '(()=>{try{return eval(%s)}catch(e){return "EXC: "+e.message}})()' % src,
            'returnByValue': True, 'awaitPromise': True})
        return r.get('result', {}).get('value')

    def errors(self):
        out = []
        for e in self.events:
            m = e.get('method')
            if m == 'Runtime.exceptionThrown':
                d = e['params']['exceptionDetails']
                out.append(str(d.get('text')) + ' ' + str((d.get('exception') or {}).get('description', ''))[:120])
            elif m == 'Runtime.consoleAPICalled' and e['params'].get('type') == 'error':
                out.append(' '.join(str(a.get('value', a.get('description', ''))) for a in e['params'].get('args', []))[:160])
        return '; '.join(out)

    def shot(self, path):
        d = self.cmd('Page.captureScreenshot', {'format': 'png'})
        open(path, 'wb').write(base64.b64decode(d['data']))

    def close(self):
        try:
            self.sock = self.ws.sock
        except Exception:
            pass


def start_chrome(width=390, height=844):
    port = 9500 + (os.getpid() % 400)
    profile = tempfile.mkdtemp(prefix='cdp-')
    args = ['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
            '--remote-debugging-port=%d' % port, '--user-data-dir=' + profile, '--no-first-run',
            '--no-default-browser-check', '--disable-dev-shm-usage', '--window-size=%d,%d' % (width, height),
            'about:blank']
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(120):
        try:
            lst = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % port, timeout=1))
            pages = [t for t in lst if t.get('type') == 'page']
            if pages:
                ws_url = pages[0]['webSocketDebuggerUrl']
                break
        except Exception:
            pass
        time.sleep(0.25)
    if not ws_url:
        proc.kill()
        raise SystemExit('chrome did not start')
    return proc, ws_url
