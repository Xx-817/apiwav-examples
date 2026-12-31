# 🌊 ApiWav — One API, 26 AI Models

Build AI-powered applications with a single API key. Access leading image, video and language models through one unified platform.

**[Get started](https://apiwav.com/?utm_source=github) · [API documentation](https://apiwav.com/?utm_source=github#/docs) · [Check prices](https://apiwav.com/?utm_source=github#/pricing)**

<p align="center">
  <img width="49%" alt="An orange cat kneading dough in a warm bakery" src="https://apiwav.com/motion/art-marmalade.webp">
  <img width="49%" alt="Lanterns reflected in a canal at sunset" src="https://apiwav.com/motion/prime-lanterns.webp">
  <br>
  <img width="49%" alt="A tiger splashing through a sunlit jungle stream" src="https://apiwav.com/motion/veo-tiger.webp">
  <img width="49%" alt="An orange soda can surrounded by citrus and splashing water" src="https://apiwav.com/motion/art-citrus.webp">
</p>

🎁 Eligible new users receive **5 free credits** after email verification. Limited availability.

## ✨ Supported models

| Task | Selected models | Examples |
| --- | --- | --- |
| 🎬 Video | Seedance 2.6, HappyWan, Wan 3.0, MAGI-2 | [JavaScript](media.mjs) · [Python](media.py) |
| 🎨 Image | GPT Image 2, Nano Banana, Seedream | [JavaScript](media.mjs) · [Python](media.py) |
| 💬 Chat | GPT-6.3 Astra, Gemini | [JavaScript](chat.mjs) · [Python](chat.py) |

## Why ApiWav?

- One API key for multiple AI models
- Image generation starting at $0.01 per image
- Pay only for what you use, with no monthly subscription
- Real-time usage logs and transparent pricing
- Free price estimates before image or video generation

## Try a free quote

[Create an API key](https://apiwav.com/?utm_source=github#/console/keys) with image access. Set `APIWAV_API_KEY` in your local environment. In Bash, this prompt keeps the key out of your command history.

```bash
read -rs -p "ApiWav API key: " APIWAV_API_KEY
echo
export APIWAV_API_KEY
```

Check the price of a square 1K image. This request only returns a quote.

```bash
curl -sS https://api.apiwav.com/v1/media/quotes \
  -H "Authorization: Bearer $APIWAV_API_KEY" \
  -H 'Content-Type: application/json' \
  --data '{"model":"gpt-image-2","resolution":"1K","ratio":"1:1","prompt":"A tiny lighthouse on a porcelain teacup island, painted in gouache."}'
```

For a USD quote, `amount_cents` is the number of credits required. One US dollar equals 100 credits. The scripts below also check the price revision before submitting a job.

## Run the examples

Use **Node.js 20+** or **Python 3.10+**. No packages to install. Run one command per row in your preferred language, from the root of this repository. Your key needs access to the selected model type.

| Action | Node.js | Python | Cost |
| --- | --- | --- | --- |
| Quote a GPT Image 2 image | `node media.mjs image` | `python media.py image` | Free |
| Quote a 6-second Seedance 2.6 video | `node media.mjs video` | `python media.py video` | Free |
| Generate an image if the quote is exactly 1 credit | `node media.mjs image --generate 1` | `python media.py image --generate 1` | 1 credit if submitted |
| Stream a GPT-6.3 Astra reply | `node chat.mjs --send` | `python chat.py --send` | Billed by token |

**Video** — Check the quote first. To accept it, append `--generate N` to the video command, replacing `N` with the exact number of credits. If the price differs, the script stops before submitting. The media examples poll for completion and show the private result link in an interactive terminal.

**Chat** — The client looks up the model, streams the answer, then prints input tokens, output tokens and credits. Without `--send`, it makes no request.

**Before retrying** — Each paid run uses a new idempotency key. If a connection drops, check your task or usage log first to avoid paying twice. Keep API keys and private result links out of client-side code, screenshots and public issues.
