"""Python 3.10+. A quote is free. --generate N authorizes exactly N US cents."""

import argparse
import http.client
import json
import os
import sys
import time
import uuid

SAMPLES = {
    "image": {
        "model": "gpt-image-2", "resolution": "1K", "ratio": "1:1",
        "prompt": "A tiny lighthouse on a porcelain teacup island, painted in gouache.",
    },
    "video": {
        "model": "seedance-2.6", "resolution": "720p", "ratio": "16:9", "duration": 6,
        "prompt": "A slow camera glide over a moonlit bay as a lighthouse beam sweeps over the waves.",
    },
}


def request(path, body=None, headers=None):
    # HTTPSConnection makes a single request and never follows redirects.
    conn = http.client.HTTPSConnection("api.apiwav.com", timeout=60)
    try:
        conn.request(
            "POST" if body else "GET", "/v1/" + path,
            json.dumps(body) if body else None,
            {
                "Authorization": "Bearer " + os.environ["APIWAV_API_KEY"],
                "Content-Type": "application/json",
                **(headers or {}),
            },
        )
        res = conn.getresponse()
        if res.status not in (200, 202):
            raise SystemExit(f"HTTP {res.status} on {path}")
        delay = res.getheader("Retry-After", "5")
        return json.load(res), max(5, int(delay)) if delay.isdigit() else 5
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("kind", choices=SAMPLES)
    parser.add_argument("--generate", type=int, metavar="N", help="Exact amount in US cents")
    args = parser.parse_args()
    if not os.getenv("APIWAV_API_KEY", "").strip():
        raise SystemExit("Set APIWAV_API_KEY first.")

    body = SAMPLES[args.kind]
    quote, _ = request("media/quotes", body)
    credits = quote.get("amount_cents")
    if (quote.get("currency") != "USD" or type(credits) is not int or credits < 1
            or not str(quote.get("revision")).isdigit()):
        raise SystemExit("Unexpected quote.")
    print(body["model"], f"USD {credits / 100:.2f} · amount_cents: {credits}")
    if args.generate is None:
        return
    if credits != args.generate:
        raise SystemExit("Price mismatch. No job submitted.")

    # Each run creates a new order. Check your task log if submission is interrupted.
    key = str(uuid.uuid4())
    print("Idempotency key:", key, flush=True)
    task, delay = request(args.kind + "s/generations", body, {
        "Idempotency-Key": key,
        "X-Price-Revision": str(quote["revision"]),
    })
    print("Task:", task["id"], flush=True)
    for _ in range(60):
        if task["status"] not in ("pending", "submitting") or delay > 60:
            break
        time.sleep(delay)
        task, delay = request("tasks/" + str(uuid.UUID(task["id"])))

    if task["status"] != "succeeded":
        print("Status:", task["status"], "Check your task log later. Do not resubmit.")
    elif sys.stdout.isatty() and task["data"][0]["url"].startswith("https://"):
        print("Private result:", task["data"][0]["url"])
    else:
        print("Ready. Open your ApiWav dashboard to view the result.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError):
        sys.exit("Could not verify response. Check your task log before submitting again.")
