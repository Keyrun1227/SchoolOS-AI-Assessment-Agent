import os
import sys
from pathlib import Path
import pytest
BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from app import main

@pytest.fixture(autouse=True)
def isolate_auth_test_state():
    original_db = main.DB_PATH
    original_secret = main.AUTH_SECRET
    original_bootstrap = os.environ.get("SCHOOL_OS_BOOTSTRAP_SECRET")
    yield
    main.DB_PATH = original_db
    main.AUTH_SECRET = original_secret
    if original_bootstrap is None:
        os.environ.pop("SCHOOL_OS_BOOTSTRAP_SECRET", None)
    else:
        os.environ["SCHOOL_OS_BOOTSTRAP_SECRET"] = original_bootstrap
    api_tests = sys.modules.get("test_api")
    if api_tests:
        while api_tests._TEST_TEMPS:
            api_tests._TEST_TEMPS.pop().cleanup()
