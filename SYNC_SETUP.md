# GitHub Gist Sync Setup Guide
## 3 steps, ~10 minutes total

Your study progress will sync automatically across all devices via a **secret GitHub Gist**
(visible only to you). The login uses GitHub OAuth, which requires a tiny free Cloudflare Worker
to handle the token exchange securely.

---

## Step 1 — Create a GitHub OAuth App (2 min)

1. Go to: https://github.com/settings/developers → **"OAuth Apps"** → **"New OAuth App"**
2. Fill in:
   - **Application name:** `CCA-F Study Hub`
   - **Homepage URL:** `https://pranaystark.github.io/cca-pragan/`
   - **Authorization callback URL:** `https://pranaystark.github.io/cca-pragan/`
3. Click **Register application**
4. On the next page, copy your **Client ID**
5. Click **"Generate a new client secret"** and copy the **Client Secret**
   ⚠️ The secret is only shown once — save it now.

---

## Step 2 — Deploy the Cloudflare Worker (5 min)

1. Sign up free at https://workers.cloudflare.com (no credit card needed)
2. Click **"Create a Worker"** → give it a name like `ccaf-auth`
3. Delete the default code and paste the contents of `cf-worker/worker.js`
4. Click **Deploy**
5. Go to **Settings → Variables** and add:
   - `GITHUB_CLIENT_ID` = *(paste your Client ID from Step 1)*
   - `GITHUB_CLIENT_SECRET` = *(paste your Client Secret from Step 1)*
   - Make sure to click **"Encrypt"** on the secret value
6. Note your Worker URL — it looks like: `https://ccaf-auth.yourname.workers.dev`

---

## Step 3 — Add your config to the hub (1 min)

Open `docs/index.html` and find these two lines near the top of the `<script>` section
(search for `REPLACE_WITH_GITHUB_CLIENT_ID`):

```js
const GITHUB_CLIENT_ID = "REPLACE_WITH_GITHUB_CLIENT_ID";
const CF_WORKER_URL    = "REPLACE_WITH_CLOUDFLARE_WORKER_URL";
```

Replace the placeholder strings:

```js
const GITHUB_CLIENT_ID = "Ov23liXXXXXXXXXXXXXX";   // your Client ID
const CF_WORKER_URL    = "https://ccaf-auth.yourname.workers.dev";
```

Save the file, commit, and push:

```bash
git add docs/index.html
git commit -m "Add GitHub Gist sync config"
git push
```

---

## How it works after setup

1. Open the hub → click **"Sync via GitHub"** in the sidebar
2. Authorize on GitHub (one-time)
3. Your progress is loaded from your secret Gist automatically
4. Progress auto-saves to Gist 60 seconds after any change
5. Use **↑ Save** and **↓ Load** buttons for instant manual sync

**On a new device:** Click "Sync via GitHub" → authorize → progress loads automatically.

---

## Security notes

- The Cloudflare Worker only exchanges the OAuth code for a token — it never sees your study data
- Your token is stored only in your browser's localStorage
- The Gist is **secret** (not searchable, only accessible with the direct URL or your token)
- You can revoke access anytime at: https://github.com/settings/applications
