# @BurkaJaalalaa Telegram Bot

A personal Telegram info & link hub built with [python-telegram-bot](https://python-telegram-bot.readthedocs.io/) (v22). It runs as a **cloud webhook** by default, with a `/health` endpoint, an inline keyboard menu, a FAQ, inline-sharing mode, and a local polling fallback for development.

## What the bot does

| Command | Description |
| --- | --- |
| `/start` | Welcome card with inline menu |
| `/about` | Bio of @BurkaJaalalaa |
| `/links` | Your links (Telegram profile + anything you add) |
| `/faq` | Selectable frequently asked questions |
| `/contact` | How to message you, plus a Share button |
| `/help` | Command list |

Bonus: typing your bot's `@username` in **any** Telegram chat brings up a shareable profile card (inline mode).

## 1. Create your bot with @BotFather

1. Open [@BotFather](https://t.me/BotFather) in Telegram.
2. Send `/newbot` and follow the prompts (e.g. name `Burka Jaalalaa Bot`, username `BurkaJaalalaaBot`).
3. Copy the **HTTP API token** BotFather gives you.
4. *(Optional)* Send `/setmycommands` to BotFather if you want, though this bot sets its own command menu automatically on startup.
5. *(Optional)* Send `/setinline` to BotFather and enter a placeholder like `Profile` to enable inline mode.

> **Keep your token secret.** Never paste it into chat, commit it to Git, or put it in `render.yaml`. Set it as an environment variable or in a local `.env` file (which is gitignored).

## 2. Personalise the content

Edit [`bot/profile.py`](bot/profile.py) — that's the only file you need to change to update your bio, links, FAQ answers, and contact note. Look for the `# TODO:` markers.

## 3. Run locally (polling)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

In `.env`, set `BOT_TOKEN=...` and `MODE=polling`, then:

```bash
python -m bot.main
```

Open Telegram, find your bot, and send `/start`. Polling needs no public URL, so it's the fastest way to test.

## 4. Deploy to the cloud (webhook)

### Option A: Render (easiest)

1. Push this repo to GitHub.
2. In [Render](https://render.com), create a **Blueprint** from `render.yaml` (or a new Web Service → Docker).
3. Add `BOT_TOKEN` as an environment variable in the Render dashboard.
4. Render automatically provides `RENDER_EXTERNAL_URL`, which the bot uses to register `https://<your-app>.onrender.com/webhook`. `WEBHOOK_SECRET_TOKEN` is auto-generated.
5. Health check: `https://<your-app>.onrender.com/health` → `{"status":"ok"}`.
6. Root URL `/` shows a status page with the command list.

### Option B: Fly.io / Railway / any Docker host

The included `Dockerfile` binds `0.0.0.0:$PORT` and runs `python -m bot.main`. Set:

- `BOT_TOKEN` (required)
- `MODE=webhook`
- `WEBHOOK_URL=https://your-public-host` (on Fly, `FLY_APP_NAME` is detected automatically)
- `WEBHOOK_SECRET_TOKEN` (recommended random string)
- `PORT` (your host's assigned port)

For example on Fly:

```bash
fly launch
fly secrets set BOT_TOKEN="..." WEBHOOK_SECRET_TOKEN="..."
fly deploy
```

### How webhook mode works

On startup the app calls `set_webhook()` with your public URL and secret token, then serves:

- `POST /webhook` — Telegram updates (validates `X-Telegram-Bot-Api-Secret-Token` when configured)
- `GET /health` — `{"status":"ok"}` (HTTP 503 when unconfigured)
- `GET /` — human-readable status page (never displays the token)

## Configuration reference

| Variable | Default | Purpose |
| --- | --- | --- |
| `BOT_TOKEN` | *(required)* | Token from @BotFather |
| `MODE` | `webhook` if `WEBHOOK_URL` set, else `polling` | `webhook` or `polling` |
| `WEBHOOK_URL` | `RENDER_EXTERNAL_URL` or `https://<FLY_APP_NAME>.fly.dev` | Public HTTPS origin of your deployment |
| `WEBHOOK_PATH` | `/webhook` | Path Telegram POSTs updates to |
| `WEBHOOK_SECRET_TOKEN` | none | Shared secret for webhook requests |
| `HOST` | `0.0.0.0` | Listen address |
| `PORT` | `8000` | Listen port |
| `PROFILE_USERNAME` | `BurkaJaalalaa` | Telegram username the bot represents |

## Tests

```bash
pip install pytest
pytest -q
```

## Troubleshooting

- **`Configuration error: BOT_TOKEN is not set`** — copy `.env.example` to `.env` and fill in the token from @BotFather.
- **Bot doesn't respond on the cloud host** — check that `WEBHOOK_URL` is public HTTPS and matches your deployment, and that `PORT` matches what your host expects. You can inspect Telegram's webhook state via `https://api.telegram.org/bot<TOKEN>/getWebhookInfo`.
- **`403 Forbidden` on `/webhook`** — `WEBHOOK_SECRET_TOKEN` doesn't match what was registered with Telegram; restart the app so it re-registers the webhook.
- **Inline sharing doesn't appear** — send `/setinline` to @BotFather for your bot.
