# LiftLine — website

Marketing / pitch site for [LiftLine](https://myliftline.com), served
by a Cloudflare Worker (account `5d74c403…`, same pattern as
`aaair.uk`). Worker name: `liftline-website`. Repo:
`thinking-fish/liftline-website`.

## Layout

```
tools/build_site.py      # SOURCE of every HTML page, sitemap.xml, robots.txt, llms.txt
tools/render_screens.py  # re-renders public/assets/screens/*.webp from tools/screens-source/
public/                  # generated pages + site.css, site.js, assets (served by ASSETS)
  alarmbox/flash/        # alarm box web flasher (hand-written, not generated)
worker.js                # redirects, HSTS, POST /contact
wrangler.toml            # production (myliftline.com)
wrangler.preview.toml    # preview Worker liftline-website-preview on workers.dev
```

Edit content in `tools/build_site.py`, then `python3 tools/build_site.py`.
Do not hand-edit the generated HTML in `public/` (it is overwritten).

Site v2 (Nov 2026): three landing pages (`/digital-information-screen`,
`/lift-advertising-screens`, `/lift-emergency-intercom`), supporting pages
under `/features/`, `/faq`, `/contact`, `/llms.txt`. No React or framework on
the live site; kiosk screens are static WebP renders. Old URLs are 301'd in
`worker.js` (`REDIRECTS`).

## Dynamic routes

| Method | Path       | Behaviour                                                               |
| ------ | ---------- | ----------------------------------------------------------------------- |
| GET    | `/*`       | Static files from `public/`. Missing files fall through to 404-page.   |
| POST   | `/contact` | JSON body `{ name, email, phone?, building?, message }` → Telegram via Claudia. |

## Secrets

Set via Wrangler:

```bash
wrangler secret put TELEGRAM_BOT_TOKEN
wrangler secret put TELEGRAM_CHAT_ID
```

Vault references — see [`claudia-vault/services/telegram.md`](https://github.com/thinking-fish/claudia-vault).

## Deploy

Preview (safe, separate Worker, `X-Robots-Tag: noindex` on workers.dev):

```bash
CLOUDFLARE_API_TOKEN=$(cat ~/.config/cloudflare/token) npx wrangler@4.42.0 deploy -c wrangler.preview.toml
```

Production (only when Andrew approves):

```bash
CLOUDFLARE_API_TOKEN=$(cat ~/.config/cloudflare/token) npx wrangler@4.42.0 deploy
```

Then in the Cloudflare dashboard, add custom domains for
`myliftline.com` and `www.myliftline.com` pointing at the Worker.
