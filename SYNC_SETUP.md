# GitHub Gist Sync — Setup Guide
## 2 steps, ~3 minutes total

Your study progress syncs across all devices via a **secret GitHub Gist** (private to you).
No server, no OAuth app, no Cloudflare needed — just a Personal Access Token.

---

## Step 1 — Create a Personal Access Token (2 min)

1. Go to: **https://github.com/settings/tokens**
2. Click **"Generate new token" → "Generate new token (classic)"**
3. Give it a name like `CCA-F Study Hub`
4. Tick the **`gist`** scope (only this one is needed)
5. Scroll down → **Generate token**
6. Copy the token (starts with `ghp_…`) — it's shown only once

---

## Step 2 — Connect in the Hub (30 seconds)

1. Open your study hub
2. Click **"🔗 Connect Gist"** in the sidebar
3. Paste your token into the prompt → press OK
4. Your progress loads automatically from any existing save

That's it. Progress auto-saves every 60 seconds and you can tap **↑ Save** / **↓ Load** manually.

---

## Using on a new device

1. Open the hub on the new device
2. Click **"🔗 Connect Gist"** → paste the same token
3. Click **↓ Load** — your progress syncs instantly

---

## Security notes

- The token is stored in your browser's `localStorage` (never leaves your device except to call the GitHub API)
- The Gist is **secret** (not public, not searchable)
- You can revoke the token anytime at: https://github.com/settings/tokens
- Minimum scope: only `gist` — no access to your repos, code, or anything else
