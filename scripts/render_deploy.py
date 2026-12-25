"""Render deploy + external quality gate + rollback.

Flow: record current live deploy (v1) -> trigger new deploy -> wait live ->
pytest against external URL -> PASS: done. FAIL: rollback to previous
deploy -> wait live -> pytest again.
Env: RENDER_API_KEY, RENDER_SERVICE_ID, GATE_BASE_URL
"""
import os
import subprocess
import sys
import time

import requests

API = "https://api.render.com/v1"
KEY = os.environ["RENDER_API_KEY"]
SVC = os.environ["RENDER_SERVICE_ID"]
BASE = os.environ.get("GATE_BASE_URL", "https://ci-quality-gate-sim.onrender.com")
H = {"Authorization": f"Bearer {KEY}", "Accept": "application/json"}


def log(*a):
    print("[pipeline]", *a, flush=True)


def deploys():
    r = requests.get(f"{API}/services/{SVC}/deploys", params={"limit": 20}, headers=H, timeout=30)
    r.raise_for_status()
    return [d["deploy"] for d in r.json()]


def wait_live(deploy_id, timeout=900):
    start = time.time()
    while time.time() - start < timeout:
        r = requests.get(f"{API}/services/{SVC}/deploys/{deploy_id}", headers=H, timeout=30)
        r.raise_for_status()
        status = r.json()["status"]
        log(f"deploy {deploy_id} status={status}")
        if status == "live":
            return True
        if status in ("build_failed", "update_failed", "canceled", "pre_deploy_failed"):
            return False
        time.sleep(15)
    return False


def gate():
    log(f"gate: pytest api-tests against external {BASE}")
    env = {**os.environ, "BASE_URL": BASE}
    return subprocess.run([sys.executable, "-m", "pytest", "api-tests", "-v"], env=env).returncode == 0


def main():
    prev = next((d for d in deploys() if d["status"] == "live"), None)
    log(f"current live deploy (rollback target): {prev['id'] if prev else None}")
    r = requests.post(f"{API}/services/{SVC}/deploys", headers=H, json={}, timeout=30)
    r.raise_for_status()
    new_id = r.json()["id"]
    log(f"triggered deploy {new_id}")
    if not wait_live(new_id):
        log("deploy failed, rolling back")
    elif gate():
        log("gate PASS, new version online")
        return 0
    else:
        log("gate FAIL, rolling back to previous version")
    if not prev:
        log("no previous deploy to roll back to")
        return 1
    r = requests.post(f"{API}/services/{SVC}/rollback", headers=H,
                      json={"deployId": prev["id"]}, timeout=30)
    r.raise_for_status()
    rb_id = r.json()["id"]
    log(f"rollback deploy {rb_id}")
    if wait_live(rb_id) and gate():
        log("rollback done, previous version online and gate PASS")
    return 1


if __name__ == "__main__":
    sys.exit(main())
