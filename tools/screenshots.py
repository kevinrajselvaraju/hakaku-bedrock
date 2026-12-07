"""Make the README screenshots (home, answer, laws at 375x812 and 1440x900) with headless Edge.

Start the site first: python -m http.server 8123 --directory frontend
Then run: python tools/screenshots.py   (writes docs/screenshots/*.png)
Standard library only. It drives Edge through its DevTools port and taps the Work example.
"""
import base64
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

EDGE = os.environ.get("EDGE", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "screenshots")
BASE = "http://localhost:8123/"
PORT = 9333

# Scroll so the answer tabs sit below the header, halfway into the gap above them.
TO_TABS = (
    "const t=document.querySelector('[role=tablist]'),h=document.querySelector('header').offsetHeight,"
    "tt=t.getBoundingClientRect().top;let mb=-1e9;"
    "document.querySelectorAll('main *').forEach(e=>{if(e.contains(t)||t.contains(e)||!e.offsetParent)return;"
    "const r=e.getBoundingClientRect();if(r.height>0&&r.bottom<=tt+1&&r.bottom>mb)mb=r.bottom});"
    "window.scrollTo(0,(mb>-1e9?mb+(tt-mb)/2:tt-12)+scrollY-h)"
)
# Tap the Work example, agree, go to step 2, get the answer, then run AFTER.
FLOW = (
    "(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));"
    "const vis=t=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t&&b.offsetParent);"
    "[...document.querySelectorAll('button.chip')].find(b=>b.textContent.trim()==='Work').click();await w(400);"
    "const a=document.getElementById('agree');if(!a.checked)a.click();vis('Next').click();await w(600);"
    "document.getElementById('play').click();await w(4000);AFTER;await w(2500);return true})()"
)


class DevTools:
    def __init__(self, ws_url):
        host, path = ws_url[len("ws://"):].split("/", 1)
        name, port = host.split(":")
        self.sock = socket.create_connection((name, int(port)))
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.send(
            f"GET /{path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode()
        )
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self.rest = buf.split(b"\r\n\r\n", 1)[1]
        self.next_id = 0

    def _read(self, n):
        while len(self.rest) < n:
            self.rest += self.sock.recv(1 << 20)
        data, self.rest = self.rest[:n], self.rest[n:]
        return data

    def _send(self, obj):
        data = json.dumps(obj).encode()
        mask = os.urandom(4)
        n = len(data)
        if n < 126:
            head = bytes([0x81, 0x80 | n])
        elif n < 65536:
            head = bytes([0x81, 0x80 | 126]) + struct.pack(">H", n)
        else:
            head = bytes([0x81, 0x80 | 127]) + struct.pack(">Q", n)
        self.sock.send(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _recv(self):
        n = self._read(2)[1] & 127
        if n == 126:
            n = struct.unpack(">H", self._read(2))[0]
        elif n == 127:
            n = struct.unpack(">Q", self._read(8))[0]
        return json.loads(self._read(n))

    def call(self, method, **params):
        self.next_id += 1
        self._send({"id": self.next_id, "method": method, "params": params})
        while True:
            reply = self._recv()
            if reply.get("id") == self.next_id:
                if "error" in reply:
                    raise RuntimeError(reply["error"])
                return reply.get("result", {})

    def js(self, expr):
        result = self.call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        return result.get("result", {}).get("value")


def shot(dt, name, width, height, page, after=None, mobile=False):
    dt.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=mobile)
    dt.call("Page.navigate", url=BASE + page)
    time.sleep(1.5)
    dt.js("sessionStorage.setItem('hakaku_intro_seen','1');localStorage.setItem('hakaku_tour_v1','1');"
          "localStorage.setItem('hakaku_lang','en');localStorage.removeItem('hakaku_case')")
    dt.call("Page.reload", ignoreCache=True)
    time.sleep(4)
    if after is None:
        dt.js("window.scrollTo(0,0)")
    else:
        dt.js(FLOW.replace("AFTER", after))
    # The page keeps a gap for its scrollbar; the picture has none, so let the page use the full width.
    dt.js("document.documentElement.style.scrollbarGutter='auto'")
    dt.js("new Promise(r=>setTimeout(r,800))")
    data = dt.call("Page.captureScreenshot", format="png")["data"]
    with open(os.path.join(OUT, name + ".png"), "wb") as f:
        f.write(base64.b64decode(data))
    print("saved", name)


def main():
    profile = tempfile.mkdtemp(prefix="hakaku-shots-")
    edge = subprocess.Popen([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                             f"--remote-debugging-port={PORT}", f"--user-data-dir={profile}", "about:blank"])
    try:
        tabs = []
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
                break
            except OSError:
                time.sleep(0.2)
        dt = DevTools([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"])
        dt.call("Page.enable")
        dt.call("Emulation.setScrollbarsHidden", hidden=True)
        shot(dt, "home-375", 375, 812, "", mobile=True)
        shot(dt, "home-1440", 1440, 900, "")
        shot(dt, "laws-375", 375, 812, "laws.html", mobile=True)
        shot(dt, "laws-1440", 1440, 900, "laws.html")
        shot(dt, "answer-375", 375, 812, "", "window.scrollTo(0,0)", mobile=True)
        shot(dt, "answer-1440", 1440, 900, "", TO_TABS)
    finally:
        edge.kill()


if __name__ == "__main__":
    main()
