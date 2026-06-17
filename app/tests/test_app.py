import sys
from pathlib import Path

# Make `import main` work when pytest runs from the app/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main
from starlette.testclient import TestClient


def test_build_messages_uses_history_when_present():
    payload = {
        "messages": [
            {"role": "user", "content": "How do I set up webhooks?"},
            {"role": "assistant", "content": "Go to Settings -> Webhooks..."},
            {"role": "user", "content": "and how do I test that?"},
        ]
    }
    assert main.build_messages(payload) == [
        ("user", "How do I set up webhooks?"),
        ("assistant", "Go to Settings -> Webhooks..."),
        ("user", "and how do I test that?"),
    ]


def test_build_messages_falls_back_to_single_message():
    assert main.build_messages({"message": "hello"}) == [("user", "hello")]


def test_build_messages_defaults_when_empty():
    assert main.build_messages({}) == [("user", "Hello")]


def test_load_faqs_shape():
    data = main.load_faqs()
    assert isinstance(data["categories"], list)
    assert isinstance(data["questions"], list)
    # Every question carries id, question text, and a category id.
    q = data["questions"][0]
    assert set(q.keys()) == {"id", "question", "category"}
    # Categories include the known taxonomy ids.
    cat_ids = {c["id"] for c in data["categories"]}
    assert {"payments", "onboarding", "authentication"} <= cat_ids


def test_get_faqs_endpoint():
    client = TestClient(main.app)
    resp = client.get("/faqs")
    assert resp.status_code == 200
    body = resp.json()
    assert "categories" in body and "questions" in body
    assert any(
        q["question"] == "How do I process refunds?" for q in body["questions"]
    )


def test_get_index_serves_html():
    client = TestClient(main.app)
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/html")
    assert "Merchant Integration Assistant" in resp.text


def test_index_has_ui_wiring():
    client = TestClient(main.app)
    html = client.get("/").text
    # Talks to both endpoints.
    assert "/faqs" in html
    assert "/invocations" in html
    # Loads the markdown + sanitizer + highlighter CDNs.
    assert "marked" in html
    assert "dompurify" in html.lower()
    assert "highlight" in html.lower()
    # Core controls exist.
    assert 'id="chat-input"' in html
    assert 'id="new-conversation"' in html
