import os
import random
import string

import time

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", "https://ci-quality-gate-sim.onrender.com")


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def credentials():
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return {"username": f"gate_{suffix}", "password": "GatePass123"}


@pytest.fixture(scope="session")
def session():
    return requests.Session()


@pytest.fixture(scope="session", autouse=True)
def wake_up(base_url):
    """Render free tier sleeps after 15 min idle; wait until it responds."""
    for _ in range(36):
        try:
            r = requests.get(f"{base_url}/", timeout=10)
            if "ci-quality-gate-sim" in r.text:
                return
        except requests.RequestException:
            pass
        time.sleep(5)
    raise RuntimeError(f"service did not wake up: {base_url}")
