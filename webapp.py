#!/usr/bin/env python3
"""Demo web app: register / login / logout. Stdlib only."""
import hashlib, html, json, os, secrets, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
VERSION = "__VERSION__"
BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "users.json")
SESSIONS = {}
def load():
    return json.load(open(DB)) if os.path.exists(DB) else {}
def save(u):
    json.dump(u, open(DB, "w"))
def hash_pw(pw, salt):
    return hashlib.sha256((salt + pw).encode()).hexdigest()
PAGE = """<!doctype html><html><head><meta charset=utf-8><title>Demo Login</title></head>
<body style="font-family:sans-serif;max-width:360px;margin:60px auto">
<h2>{title}</h2><p style="color:red">{msg}</p>
<form method="post" action="{action}">
<p><input name="username" placeholder="username" required style="width:100%;padding:8px"></p>
<p><input name="password" type="password" placeholder="password" required style="width:100%;padding:8px"></p>
<button style="width:100%;padding:10px">{btn}</button></form>
<p>{alt}</p></body></html>"""
class H(BaseHTTPRequestHandler):
    def send_html(self, body, code=200, cookie=None):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if cookie: self.send_header("Set-Cookie", cookie)
        self.end_headers(); self.wfile.write(body.encode())
    def redirect(self, to, cookie=None):
        self.send_response(302); self.send_header("Location", to)
        if cookie: self.send_header("Set-Cookie", cookie)
        self.end_headers()
    def user(self):
        for part in self.headers.get("Cookie", "").split(";"):
            if part.strip().startswith("session="):
                return SESSIONS.get(part.strip()[8:])
    def do_GET(self):
        if self.path == "/register":
            self.send_html(PAGE.format(title="Register", msg="", action="/register", btn="Register", alt='<a href="/login">Login</a>'))
        elif self.path == "/logout":
            self.redirect("/login", "session=; Max-Age=0")
        elif self.path == "/health":
            self.send_html(json.dumps({"status": "ok", "version": VERSION}))
        elif self.user():
            self.send_html(f"<!doctype html><meta charset=utf-8><body><h2>Welcome, {html.escape(self.user())}</h2><p>Login OK ({VERSION})</p><a href='/logout'>Logout</a></body>")
        else:
            self.send_html(PAGE.format(title="Login", msg="", action="/login", btn="Login", alt='<a href="/register">Register</a>'))
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(n).decode())
        name = form.get("username", [""])[0].strip()
        pw = form.get("password", [""])[0]
        users = load()
        if self.path == "/register":
            if not name or not pw or name in users:
                self.send_html(PAGE.format(title="Register", msg="username exists or empty", action="/register", btn="Register", alt='<a href="/login">Login</a>')); return
            salt = secrets.token_hex(8)
            users[name] = {"salt": salt, "hash": hash_pw(pw, salt)}; save(users)
            self.redirect("/login"); return
        rec = users.get(name)
        # v2 bug: login always fails
        ok = bool(rec) and VERSION != "v2" and rec["hash"] == hash_pw(pw, rec["salt"])
        if ok:
            token = secrets.token_hex(16); SESSIONS[token] = name
            self.redirect("/", f"session={token}; HttpOnly")
        else:
            self.send_html(PAGE.format(title="Login", msg="wrong username or password", action="/login", btn="Login", alt='<a href="/register">Register</a>'))
    def log_message(self, *a): pass
if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"http://localhost:{port} version={VERSION}")
    HTTPServer(("127.0.0.1", port), H).serve_forever()
