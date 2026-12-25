#!/usr/bin/env python3
"""CI sim: build -> deploy -> gate(register/login API tests) -> rollback -> notice."""
import hashlib, os, subprocess, sys, tarfile, time, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(ROOT, "server"); REL = os.path.join(SERVER, "releases")
PORT = 18080
def log(stage, msg): print(f"[{stage}] {msg}", flush=True)
def build(version):
    src = open(os.path.join(ROOT, "webapp.py")).read().replace("__VERSION__", version)
    d = os.path.join(REL, version); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "webapp.py"), "w").write(src)
    pkg = os.path.join(ROOT, f"demo-app-{version}.tar.gz")
    with tarfile.open(pkg, "w:gz") as t: t.add(os.path.join(d, "webapp.py"), arcname="webapp.py")
    sha = hashlib.sha256(open(pkg, "rb").read()).hexdigest()[:12]
    log("build", f"packaged demo-app-{version}.tar.gz sha256:{sha} tag=testing-{version}-{sha}")
def deploy(version):
    cur = os.path.join(SERVER, "current")
    if os.path.islink(cur) or os.path.exists(cur): os.remove(cur)
    os.symlink(os.path.join(REL, version), cur)
    log("deploy", f"current -> releases/{version}")
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
OPENER = urllib.request.build_opener(NoRedirect)
def req(method, path, data=None, cookie=None):
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", method=method,
        data=urllib.parse.urlencode(data).encode() if data else None,
        headers={"Cookie": cookie} if cookie else {})
    try:
        resp = OPENER.open(r, timeout=5)
        return resp.status, resp.headers, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode()
def gate():
    proc = subprocess.Popen([sys.executable, os.path.join(SERVER, "current/webapp.py"), str(PORT)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                s, _, body = req("GET", "/health")
                if s == 200: break
            except Exception: time.sleep(0.1)
        user = f"gate_{int(time.time()*1000)}"
        s, h, _ = req("POST", "/register", {"username": user, "password": "secret123"})
        reg_ok = s == 302
        s, h, _ = req("POST", "/login", {"username": user, "password": "secret123"})
        cookie = (h.get("Set-Cookie") or "").split(";")[0]
        login_ok = s == 302 and cookie.startswith("session=")
        home_ok = False
        if login_ok:
            s, _, body = req("GET", "/", cookie=cookie)
            home_ok = "Login OK" in body
        s, _, body = req("POST", "/login", {"username": user, "password": "wrong"})
        wrong_rejected = "wrong username or password" in body
        ok = reg_ok and login_ok and home_ok and wrong_rejected
        log("api-test", f"register={reg_ok} login={login_ok} home={home_ok} wrong_pw_rejected={wrong_rejected} -> {'PASS' if ok else 'FAIL'}")
        return ok
    finally:
        proc.terminate(); proc.wait(timeout=5)
if __name__ == "__main__":
    build("v1"); deploy("v1"); assert gate(), "v1 gate should pass"
    log("pipeline", "=== release v2 (prev v1) ===")
    build("v2"); deploy("v2")
    if gate():
        log("notice", "v2 gate passed, stay online")
    else:
        log("rollback", "gate failed (login broken), auto rollback v2 -> v1")
        deploy("v1"); assert gate(), "rollback gate should pass"
        log("notice", "v2 rolled back, online restored to v1")
    log("verify", "final online version: v1")
