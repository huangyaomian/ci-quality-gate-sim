#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys, tarfile, time
ROOT = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(ROOT, "server"); REL = os.path.join(SERVER, "releases")
def log(stage, msg): print(f"[{stage}] {msg}", flush=True)
def build(version):
    src = open(os.path.join(ROOT, "app/app.py")).read().replace("__VERSION__", version)
    d = os.path.join(REL, version); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "app.py"), "w").write(src)
    pkg = os.path.join(ROOT, f"demo-app-{version}.tar.gz")
    with tarfile.open(pkg, "w:gz") as t: t.add(os.path.join(d, "app.py"), arcname="app.py")
    sha = hashlib.sha256(open(pkg, "rb").read()).hexdigest()[:12]
    log("build", f"packaged demo-app-{version}.tar.gz sha256:{sha} tag=testing-{version}-{sha}")
    return d
def deploy(version):
    cur = os.path.join(SERVER, "current")
    if os.path.islink(cur) or os.path.exists(cur): os.remove(cur)
    os.symlink(os.path.join(REL, version), cur)
    log("deploy", f"current -> releases/{version}")
def run(cmd):
    return json.loads(subprocess.check_output([sys.executable, os.path.join(SERVER, "current/app.py"), cmd]))
def gate():
    h, p = run("health"), run("price")
    ok = h["status"] == "ok" and p["price"] == 100
    log("api-test", f"health={h} price={p} -> {'PASS' if ok else 'FAIL expected price 100'}")
    return ok
if __name__ == "__main__":
    build("v1"); deploy("v1"); assert gate()
    log("pipeline", "=== release v2 (prev v1) ===")
    build("v2"); deploy("v2")
    if gate():
        log("notice", "v2 gate passed, stay online")
    else:
        log("rollback", "gate failed, auto rollback v2 -> v1")
        deploy("v1"); assert gate()
        log("notice", "v2 rolled back, online restored to v1")
    log("verify", f"final online: {run('health')}")
