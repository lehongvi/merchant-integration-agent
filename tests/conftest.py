import os

# main.py validates these at import time and constructs the LLM client.
# Dummy values let tests import the app without real credentials; no network
# call happens at construction time.
os.environ.setdefault("LLM_MODEL", "dummy-model")
os.environ.setdefault("LLM_BASE_URL", "http://localhost:9999/v1")
os.environ.setdefault("LLM_API_KEY", "sk-dummy")
