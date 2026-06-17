import sys
from pathlib import Path

# Make `import main` work when pytest runs from the app/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main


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
