"""Python 3.10+. Only --send makes a billable request."""
import json
import os
import sys
import uuid
from contextlib import closing
from http.client import HTTPException, HTTPSConnection

MODEL = "gpt-6.3-astra"


def chat():
    key = os.getenv("APIWAV_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set APIWAV_API_KEY to a key with text access.")
    headers = {"Authorization": f"Bearer {key}"}

    # The free model lookup returns the current price revision for this key.
    with closing(HTTPSConnection("api.apiwav.com", timeout=15)) as conn:
        conn.request("GET", "/v1/models", headers=headers)
        catalog = conn.getresponse()
        if catalog.status != 200:
            raise RuntimeError(f"Model lookup failed (HTTP {catalog.status}).")
        models = json.load(catalog)["data"]
    rate = next((m for m in models if m["type"] == "text" and m["id"] == MODEL), None)
    if not rate or not rate.get("revision"):
        raise RuntimeError(f"{MODEL} is unavailable for this key.")

    headers.update({
        "Content-Type": "application/json",
        "X-Price-Revision": rate["revision"],
        "Idempotency-Key": str(uuid.uuid4()),
    })
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": "Explain an API in one short sentence."}],
        "max_tokens": 512, "stream": True, "stream_options": {"include_usage": True},
    })
    with closing(HTTPSConnection("api.apiwav.com", timeout=120)) as conn:
        conn.request("POST", "/v1/chat/completions", body=body, headers=headers)
        reply = conn.getresponse()
        if request_id := reply.getheader("X-Request-Id"):
            print("Request ID:", request_id, file=sys.stderr)
        if reply.status != 200:
            raise RuntimeError(f"Chat failed (HTTP {reply.status}).")

        receipt = None
        for line in reply:
            if not line.startswith(b"data:"):
                continue  # Skip heartbeats and empty lines.
            payload = line[5:].strip()
            if payload == b"[DONE]":
                if not receipt or receipt.get("lumio", {}).get("credits") is None:
                    break
                usage = receipt["usage"]
                print(f"\nInput: {usage['prompt_tokens']}  Output: {usage['completion_tokens']}"
                      f"  Credits: {receipt['lumio']['credits']}")
                return
            event = json.loads(payload)
            if event.get("error"):
                raise RuntimeError(f"Chat stopped: {event['error']}")
            if event.get("usage"):
                receipt = event
            if event.get("choices"):
                text = event["choices"][0].get("delta", {}).get("content")
                if text:
                    print(text, end="", flush=True)
        raise RuntimeError("Incomplete stream or missing usage receipt.")


if __name__ == "__main__":
    if sys.argv[1:] != ["--send"]:
        print("No request sent. Run python chat.py --send to spend credits.")
    else:
        try:
            chat()
        except RuntimeError as error:
            sys.exit(f"{error} Check your usage log before retrying.")
        except (OSError, HTTPException, ValueError, KeyError, TypeError):
            sys.exit("Request or response failed. Check your usage log before retrying.")
