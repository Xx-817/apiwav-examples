"""Python 3.10+. Only --send makes a billable request."""
import argparse
import json
import os
import re
import sys
import uuid
from decimal import Decimal
from pathlib import Path
from contextlib import closing
from http.client import HTTPException, HTTPSConnection

PROMPTS = json.loads(Path(__file__).with_name("prompts.json").read_text(encoding="utf-8"))


def chat(args):
    key = os.getenv("APIWAV_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set APIWAV_API_KEY first.")
    headers = {"Authorization": f"Bearer {key}"}

    # The free model lookup returns the current price revision for this key.
    with closing(HTTPSConnection("api.apiwav.com", timeout=15)) as conn:
        conn.request("GET", "/v1/models", headers=headers)
        catalog = conn.getresponse()
        if catalog.status != 200:
            raise RuntimeError(f"Model lookup failed (HTTP {catalog.status}).")
        models = json.load(catalog)["data"]
    if args.list:
        for item in models:
            print(item["type"], item["id"])
        if not models:
            print("No models available. Check your key permissions.")
        return
    rate = next((m for m in models if m["type"] == "text" and m["id"] == args.model), None)
    if not rate or not rate.get("revision"):
        raise RuntimeError(f"{args.model} is unavailable for this key.")

    headers.update({
        "Content-Type": "application/json",
        "X-Price-Revision": rate["revision"],
        "Idempotency-Key": str(uuid.uuid4()),
    })
    body = json.dumps({
        "model": args.model,
        "messages": [{"role": "user", "content": PROMPTS[args.example]}],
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
                      f"  USD: {Decimal(str(receipt['lumio']['credits'])) / 100:.8f}")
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
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="List accessible models for free")
    action.add_argument("--send", action="store_true", help="Send one paid message")
    parser.add_argument("model", nargs="?", default="gpt-6.3-astra")
    parser.add_argument("example", nargs="?", choices=PROMPTS, default="hello")
    args = parser.parse_args()
    if not args.send and len(sys.argv) > (2 if args.list else 1):
        parser.error("Only --send takes a model and an example.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", args.model):
        parser.error("Use an exact model ID from --list.")
    if not (args.list or args.send):
        parser.print_help()
    else:
        try:
            chat(args)
        except RuntimeError as error:
            sys.exit(f"{error} Check your usage log before retrying.")
        except (OSError, HTTPException, ValueError, KeyError, TypeError):
            sys.exit("Request or response failed. Check your usage log before retrying.")
