import os
import random
import string

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:18080")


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
