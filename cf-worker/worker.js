/**
 * CCA-F Study Hub — GitHub OAuth Token Exchange Worker
 * Deploy this to Cloudflare Workers (free plan is fine).
 *
 * Set these two Environment Variables in the Cloudflare dashboard:
 *   GITHUB_CLIENT_ID     — from your GitHub OAuth App
 *   GITHUB_CLIENT_SECRET — from your GitHub OAuth App
 */

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // CORS preflight
    if (request.method === "OPTIONS") {
      return new Response(null, {
        headers: {
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Methods": "GET, OPTIONS",
          "Access-Control-Allow-Headers": "Content-Type",
        },
      });
    }

    // Only handle /exchange?code=...
    if (url.pathname !== "/exchange") {
      return new Response("Not found", { status: 404 });
    }

    const code = url.searchParams.get("code");
    if (!code) {
      return jsonResponse({ error: "Missing code parameter" }, 400);
    }

    // Exchange code for access token with GitHub
    const ghRes = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { Accept: "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({
        client_id: env.GITHUB_CLIENT_ID,
        client_secret: env.GITHUB_CLIENT_SECRET,
        code,
      }),
    });

    const ghData = await ghRes.json();

    if (ghData.error || !ghData.access_token) {
      return jsonResponse({ error: ghData.error_description || "GitHub auth failed" }, 400);
    }

    return jsonResponse({ access_token: ghData.access_token });
  },
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json",
      "Access-Control-Allow-Origin": "*",
    },
  });
}
