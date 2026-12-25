import os
import random
import string

import pytest
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("BASE_URL", "https://ci-quality-gate-sim.onrender.com")


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def credentials():
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return {"username": f"ui_{suffix}", "password": "UiPass123"}


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture()
def page(browser):
    ctx = browser.new_context()
    pg = ctx.new_page()
    pg.set_default_timeout(60000)  # Render free tier wake-up
    yield pg
    ctx.close()
