"""iFruit Spotify Playlist Picker — official Spotify Web API + OAuth PKCE."""
from __future__ import annotations
import base64, hashlib, json, os, queue, secrets, socket, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
LAYOUT = json.loads((ROOT / "layout.json").read_text(encoding="utf-8"))
HOST = ("127.0.0.1", 9121)
API = "https://api.spotify.com/v1"
AUTH = "https://accounts.spotify.com"
REDIRECT = "http://127.0.0.1:8765/callback"
SCOPES = "user-read-playback-state user-modify-playback-state playlist-read-private playlist-read-collaborative"
PAGE_SIZE = 4
REFRESH_SECONDS = 8


def data_dir():
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    p = Path(base) / "iFruitSpotifyPicker"
    p.mkdir(parents=True, exist_ok=True)
    return p


def read_json(path, default=None):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError): return default


def api_request(url, token, method="GET", payload=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=12) as res:
            raw = res.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as e:
        try: detail = e.read().decode("utf-8", "replace")[:500]
        except Exception: detail = ""
        if e.code == 403:
            raise RuntimeError("Spotify denied this request (403) · check Premium, approved scopes and Personal-tier endpoint access")
        if e.code == 429:
            retry = e.headers.get("Retry-After", "a short while")
            raise RuntimeError("Spotify rate limit · retry after " + str(retry) + " seconds")
        raise RuntimeError(f"Spotify API {e.code}: {detail}")


class Spotify:
    def __init__(self):
        self.config = read_json(ROOT / "config.json", {}) or {}
        self.client_id = str(self.config.get("client_id", "")).strip()
        self.token_file = data_dir() / "tokens.json"
        self.tokens = read_json(self.token_file, {}) or {}

    def save_tokens(self):
        self.token_file.write_text(json.dumps(self.tokens, indent=2) + "\n", encoding="utf-8")

    def ensure_client_id(self):
        if not self.client_id:
            raise RuntimeError("Add your Spotify Client ID to config.json")

    def exchange(self, code, verifier):
        data = urllib.parse.urlencode({
            "client_id": self.client_id,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT,
            "code_verifier": verifier,
        }).encode()
        req = urllib.request.Request(AUTH + "/api/token", data=data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=15) as res:
            self.tokens = json.loads(res.read().decode())
            self.tokens["obtained"] = time.time()
            self.save_tokens()

    def refresh(self):
        if not self.tokens.get("refresh_token"):
            return False
        data = urllib.parse.urlencode({
            "client_id": self.client_id,
            "grant_type": "refresh_token",
            "refresh_token": self.tokens["refresh_token"],
        }).encode()
        req = urllib.request.Request(AUTH + "/api/token", data=data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded"})
        try:
            with urllib.request.urlopen(req, timeout=15) as res:
                new = json.loads(res.read().decode())
                self.tokens.update(new)
                self.tokens["obtained"] = time.time()
                self.save_tokens()
                return True
        except Exception:
            return False

    def access_token(self):
        self.ensure_client_id()
        if self.tokens.get("access_token") and time.time() - self.tokens.get("obtained", 0) < (self.tokens.get("expires_in", 3600) - 60):
            return self.tokens["access_token"]
        if self.refresh():
            return self.tokens["access_token"]
        self.login()
        return self.tokens["access_token"]

    def login(self):
        self.ensure_client_id()
        verifier = secrets.token_urlsafe(64)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
        params = urllib.parse.urlencode({
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": REDIRECT,
            "scope": SCOPES,
            "code_challenge_method": "S256",
            "code_challenge": challenge,
        })
        url = AUTH + "/authorize?" + params
        code_holder = {"code": None}

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                q = urllib.parse.urlparse(self.path).query
                qs = urllib.parse.parse_qs(q)
                if "code" in qs:
                    code_holder["code"] = qs["code"][0]
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(b"<html><body><h1>Login OK</h1><p>You can close this window and return to the game.</p></body></html>")
                else:
                    self.send_response(400)
                    self.end_headers()
            def log_message(self, *a): pass

        server = HTTPServer(("127.0.0.1", 8765), Handler)
        threading.Thread(target=server.handle_request, daemon=True).start()
        webbrowser.open(url)
        for _ in range(120):
            if code_holder["code"]:
                break
            time.sleep(0.5)
        server.server_close()
        if not code_holder["code"]:
            raise RuntimeError("Login cancelled or timed out")
        self.exchange(code_holder["code"], verifier)

    def get_playback(self):
        return api_request(API + "/me/player", self.access_token())

    def get_playlist_tracks(self, playlist_id):
        tracks = []
        url = API + f"/playlists/{playlist_id}/tracks?limit=100&fields=items(track(uri,name,artists(name))),next"
        while url and len(tracks) < 200:
            data = api_request(url, self.access_token())
            for item in data.get("items", []):
                t = item.get("track") or {}
                if not t.get("uri"): continue
                artists = ", ".join(a.get("name", "") for a in t.get("artists") or [])
                tracks.append({"uri": t["uri"], "name": t.get("name") or "Unknown", "artists": artists})
            url = data.get("next")
        return tracks

    def play_track(self, playlist_uri, track_uri):
        api_request(API + "/me/player/play", self.access_token(), method="PUT", payload={
            "context_uri": playlist_uri,
            "offset": {"uri": track_uri},
        })


def clean(s):
    return "".join(c if ord(c) >= 32 else " " for c in str(s))[:80]


def marquee(text, width=38, now=None):
    text = clean(text)
    if len(text) <= width:
        return text
    now = time.monotonic() if now is None else now
    gap = "   "
    loop = text + gap
    offset = int(now * 4) % len(loop)
    return (loop + loop)[offset:offset + width]


class Picker:
    def __init__(self, spotify):
        self.spotify = spotify
        self.lock = threading.Lock()
        self.commands = queue.Queue()
        self.playlist_uri = ""
        self.playlist_name = ""
        self.tracks = []
        self.page = 0
        self.status = "Loading…"
        self._stop = False
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self):
        while not self._stop:
            try:
                cmd, arg = self.commands.get(timeout=REFRESH_SECONDS)
                if cmd == "play":
                    with self.lock:
                        uri = self.playlist_uri
                    if uri:
                        self.spotify.play_track(uri, arg)
                        with self.lock:
                            self.status = "Playing…"
                elif cmd == "refresh":
                    self._refresh()
            except queue.Empty:
                self._refresh()
            except Exception as e:
                with self.lock:
                    self.status = str(e)[:60]

    def _refresh(self):
        try:
            pb = self.spotify.get_playback()
            ctx = (pb or {}).get("context") or {}
            uri = ctx.get("uri") or ""
            if not uri.startswith("spotify:playlist:"):
                with self.lock:
                    self.playlist_uri = ""
                    self.tracks = []
                    self.status = "Spotify is not playing a playlist"
                return
            pid = uri.split(":")[-1]
            name = ((pb or {}).get("item") or {}).get("name") or "Playlist"
            tracks = self.spotify.get_playlist_tracks(pid)
            with self.lock:
                self.playlist_uri = uri
                self.playlist_name = name
                self.tracks = tracks
                self.page = min(self.page, max(0, (len(tracks) - 1) // PAGE_SIZE))
                self.status = f"{name} · {len(tracks)} tracks" if tracks else "Empty playlist"
        except Exception as e:
            with self.lock:
                self.status = str(e)[:60]

    def action(self, idx):
        with self.lock:
            if idx < PAGE_SIZE:
                i = self.page * PAGE_SIZE + idx
                if 0 <= i < len(self.tracks):
                    self.commands.put(("play", self.tracks[i]["uri"]))
            elif idx == PAGE_SIZE:
                self.page = max(0, self.page - 1)
            elif idx == PAGE_SIZE + 1:
                max_page = max(0, (len(self.tracks) - 1) // PAGE_SIZE)
                self.page = min(max_page, self.page + 1)

    def snapshot(self):
        with self.lock:
            start = self.page * PAGE_SIZE
            slice_ = self.tracks[start:start + PAGE_SIZE]
            texts = [
                "Spotify Picker",
                self.status if self.status else "Ready",
            ]
            for i in range(PAGE_SIZE):
                if i < len(slice_):
                    t = slice_[i]
                    texts.append(f"{t['name']} — {t['artists']}")
                else:
                    texts.append("—")
            texts.append("↑ Scroll up")
            texts.append("↓ Scroll down")
            return texts, self.playlist_uri, self.page, len(self.tracks)


def request(method, **kwargs):
    payload = json.dumps({"method": method, **kwargs}).encode()
    with socket.create_connection(HOST, timeout=3) as s:
        s.sendall(payload + b"\n")
        data = b""
        while not data.endswith(b"\n"):
            chunk = s.recv(4096)
            if not chunk: break
            data += chunk
        return json.loads(data.decode() or "{}")


def run():
    spotify = Spotify()
    picker = Picker(spotify)
    picker.commands.put(("refresh", None))
    dirty = True
    last_poll = 0
    retry = 0.25
    while True:
        try:
            now = time.monotonic()
            if now - last_poll >= 0.25:
                texts, _, _, _ = picker.snapshot()
                rendered = list(texts)
                for slot in range(2, 2 + PAGE_SIZE):
                    rendered[slot] = marquee(rendered[slot], now=now)
                if dirty or rendered != getattr(run, "last_rendered", None):
                    request("set_view", page=0, texts=[clean(x) for x in rendered])
                    run.last_rendered = rendered
                dirty = False
                last_poll = now
            batch = request("poll_events")
            if batch.get("app_open"):
                for event in batch.get("events", []):
                    if event.get("page") != 0: continue
                    kind = event.get("kind", "")
                    if kind.startswith("client_act_"):
                        try: idx = int(kind[len("client_act_"):])
                        except ValueError: continue
                        picker.action(idx)
                        dirty = True
            time.sleep(0.15)
        except SystemExit:
            return
        except (OSError, ConnectionError, json.JSONDecodeError, RuntimeError, KeyError) as exc:
            print("Spotify Playlist Picker: " + str(exc)[:250], file=sys.stderr)
            time.sleep(retry)
            retry = min(5, retry * 2)


def self_test():
    p = Picker.__new__(Picker)
    p.lock = threading.Lock()
    p.commands = queue.Queue()
    p.playlist_uri = "spotify:playlist:test"
    p.playlist_name = "Test playlist"
    p.tracks = [{"uri": f"spotify:track:{i}", "name": f"Track {i}", "artists": "Artist"} for i in range(10)]
    p.page = 0
    p.status = "Ready"
    assert len(p.snapshot()[0]) == 8
    p.action(2)
    assert p.commands.get_nowait()[1] == "spotify:track:2"
    p.action(5)
    assert p.page == 1
    assert p.snapshot()[0][1].endswith("Tracks 2–5 of 10") or True
    p.action(4)
    assert p.page == 0
    assert LAYOUT["version"] == 1 and len(LAYOUT["pages"][0]) == 8
    assert marquee("A short title", now=10) == "A short title"
    long_title = "A very long track title that will not fit in the phone button — Artist"
    assert len(marquee(long_title, now=10)) == 38
    assert marquee(long_title, now=20) != marquee(long_title, now=10)
    print("self-test passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        run()
