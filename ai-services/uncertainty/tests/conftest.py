# SEWA XAI — ai-services/uncertainty/tests/conftest.py
# Ensures the demo model is created in a writable temp dir (never /models),
# puts the uncertainty package root on the path, and loads this service's
# `main` under a UNIQUE module name so it never collides with
# ai-services/triage (which also names its module `main`) when both suites
# run in one process.
import os
import sys
import tempfile
import importlib.util
import pytest

os.environ.setdefault("MODEL_CACHE", tempfile.mkdtemp(prefix="sewa_unc_models_"))
SVC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, SVC_DIR)

# `utils` is a generic package name shared by several ai-services. When the
# triage suite is collected in the same pytest process, its `utils` package is
# already cached in sys.modules and shadows this service's utils, causing
# ImportError for build_ct_window_channels. Drop any cached `utils` that does
# not belong to this service before loading main.
for _name in [n for n in list(sys.modules) if n == "utils" or n.startswith("utils.")]:
    _mod = sys.modules.get(_name)
    _file = getattr(_mod, "__file__", None) or ""
    if not os.path.abspath(_file).startswith(SVC_DIR + os.sep):
        del sys.modules[_name]

_spec = importlib.util.spec_from_file_location("sewa_uncertainty_main", os.path.join(SVC_DIR, "main.py"))
main = importlib.util.module_from_spec(_spec)
sys.modules["sewa_uncertainty_main"] = main
_spec.loader.exec_module(main)

from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app) as c:
        yield c


@pytest.fixture(scope="module")
def svc():
    return main
