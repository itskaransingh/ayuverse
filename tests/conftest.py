import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
os.environ.setdefault("AYUVERSE_DB", os.path.join(tempfile.mkdtemp(), "test.db"))
os.environ.pop("AYURPARAM_URL", None)
