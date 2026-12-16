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
