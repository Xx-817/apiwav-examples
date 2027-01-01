# ApiWav API examples · Python & Node.js

[简体中文](README.zh-CN.md) · [API guide](https://apiwav.com/docs/guide?step=code&utm_source=github) · [Current prices](https://apiwav.com/pricing?utm_source=github) · [Model directory](https://apiwav.com/models?utm_source=github)

**Which models can my key use? How much will a six-second video cost?** Find out before sending a paid request. These examples use the Python or Node.js standard library.

Prefer a desktop client? See the [Cherry Studio and WorkBuddy setup guide](https://apiwav.com/docs/guide?step=apps&utm_source=github). For a browser session without an API key, try [web chat](https://apiwav.com/chat?utm_source=github). Sending a message uses your balance.

## 1. Check your key for free

Install Python 3.10+ **or** Node.js 20+. [Create an ApiWav key](https://apiwav.com/console/keys?utm_source=github) with only the permissions you need. Save the full value once. Set a [spending limit](https://apiwav.com/console/risk?utm_source=github) before paid tests.

```sh
git clone https://github.com/Xx-817/apiwav-examples.git
cd apiwav-examples
```

Set the key for this terminal session. Keep it out of browser scripts, source files and public issues.

**Bash**

```bash
read -rs -p "ApiWav API key: " APIWAV_API_KEY
echo
export APIWAV_API_KEY
```

**PowerShell**

```powershell
$env:APIWAV_API_KEY = [Net.NetworkCredential]::new('', (Read-Host 'ApiWav API key' -AsSecureString)).Password
```

Choose one column below. Each command only lists models or requests a price. None starts a generation.

| Free check | Python | Node.js |
| --- | --- | --- |
| List model types and IDs available to your key | `python chat.py --list` | `node chat.mjs --list` |
| Quote one square GPT Image 2 image at 1K | `python media.py image` | `node media.mjs image` |
| Quote six seconds of Seedance 2.6 at 720p | `python media.py video` | `node media.mjs video` |

Look for the exact model ID next to its type. An image-only key cannot send chat messages. A quote shows both USD and `amount_cents`. For example, 37 means $0.37. Use the value from your own quote.

## 2. Compare two policies with streaming chat

A florist receives a damage photo on Friday. Can support promise a replacement shipment by Sunday? Compare “ship within 48 hours of receiving a photo” with “process within two business days of approval.”

Read the [two prompts](prompts.json) or follow the [OpenClaw knowledge comparison tutorial](https://apiwav.com/blog/daily-openclaw-knowledge-version-comparison?utm_source=github). The example uses fictional text. It has no connection to your workspace or knowledge base.

**Paid** — pick **one** command. It sends one message with a 512-token output limit. You can replace the model with any text ID returned by `--list`.

```sh
python chat.py --send gpt-6.3-astra policy-en
```

```sh
node chat.mjs --send gpt-6.3-astra policy-en
```

Check whether the answer distinguishes approval from receipt, business days from hours, and processing from shipping. The new policy does not guarantee Sunday shipment. The stream ends with input and output token counts and the USD charge. The API field `lumio.credits` is in US cents, including fractional cents.

## 3. Submit media only after accepting the price

<p align="center">
  <img width="49%" alt="An orange cat kneading dough in a warm bakery" src="https://apiwav.com/motion/art-marmalade.webp">
  <img width="49%" alt="Lanterns reflected in a canal at sunset" src="https://apiwav.com/motion/prime-lanterns.webp">
  <br>
  <img width="49%" alt="A tiger splashing through a sunlit jungle stream" src="https://apiwav.com/motion/veo-tiger.webp">
  <img width="49%" alt="An orange soda can surrounded by citrus and splashing water" src="https://apiwav.com/motion/art-citrus.webp">
</p>

**Paid** — append `--generate N` to one image or video quote command. Replace `N` with the exact integer `amount_cents`. The script requests another quote, stops on a price mismatch and submits its revision with a new idempotency key. It polls the task and only prints a private result link in an interactive terminal.

Each paid run is a **new** request. If the connection drops, check [usage](https://apiwav.com/console/usage?utm_source=github) or [tasks](https://apiwav.com/console/tasks?utm_source=github) before retrying. Never post your key or private result links. Clear the variable with `unset APIWAV_API_KEY` in Bash or `Remove-Item Env:APIWAV_API_KEY` in PowerShell.

[Chat API](https://apiwav.com/docs/chat?utm_source=github) · [Image API](https://apiwav.com/docs/gpt-image-2?utm_source=github) · [Video API](https://apiwav.com/docs/seedance-2.6?utm_source=github) · [Error guide](https://apiwav.com/docs/errors?utm_source=github)
