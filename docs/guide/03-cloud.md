> Part 3 of 14 · produces: the project hotspot, a Supabase database, a Discord warnings channel everyone has joined, a Claude API key, and filled-in `secrets.h` and `config.js` · about 1–1.5 h

# 3. Cloud and hotspot

Everything the gateway talks to on the internet, set up once. The node never talks to the internet: it only talks to the gateway (the course's definition of a sensor node).

| Service | Used for | Key goes in |
|---|---|---|
| Phone hotspot | the network both boards and the photo upload share | `WIFI_SSID`, `WIFI_PASS` in both `secrets.h` |
| Supabase | the database (M5) and live updates to the dashboard | gateway `secrets.h` and `dashboard/config.js` |
| Discord webhook | the warning message (M6) | gateway `secrets.h` (webhook URL), `dashboard/config.js` (invite link) |
| Claude API | the desk-photo check (part of M4) | gateway `secrets.h` |

## 3.1 Pick the hotspot

The university Wi-Fi rarely works with ESP32 boards, so the project runs on a phone hotspot. ESP-NOW (node → gateway) runs on the same Wi-Fi channel as the hotspot, so **both boards must join the same hotspot**.

**Do:**
1. Pick **one phone** to be the hotspot for the whole project, and keep using it.
2. Use the **2.4 GHz** band. On an iPhone, turn on **Maximize Compatibility**.
3. Turn **off** any setting that stops connected devices from talking to each other (often called "client isolation", "AP isolation" or "private network"). The node posts each photo straight to the gateway over the hotspot, and updates over Wi-Fi (step 11.6) also need it.
4. Keep the phone's **mobile data on**: the gateway needs the internet.
5. Put the hotspot name and password into `WIFI_SSID` and `WIFI_PASS` in **both** `firmware/node/secrets.h` and `firmware/gateway/secrets.h`.

**Check:** both files have the same name and password, and `git status` still does not list them.

**If it fails later:** if the gateway never hears the node, or photos never arrive, the cause is almost always here: different hotspots, a 5 GHz-only hotspot, or client isolation. If you ever change phones, give the new hotspot the **same name and password**, so no board needs re-flashing. That is also how to prepare the spare hotspot for demo day (Part 14).

## 3.2 Supabase: the database

**Do:**
1. Go to supabase.com, sign in and click **New project**. Pick the region closest to you (Singapore).
2. Wait for it to finish setting up, then open **SQL Editor → New query**.
3. Paste the whole of [`cloud/schema.sql`](../../cloud/schema.sql) and click **Run**. It is safe to run again after it changes: it only adds what is missing and never deletes data.
4. Open **Project Settings → API**. Copy the **Project URL** into `SUPABASE_URL` and the **anon public** key into `SUPABASE_ANON_KEY` in `firmware/gateway/secrets.h`. Keep both open for step 3.6.

**Never** use the `service_role` key, on a board or in the dashboard. The anon key is meant to be public: the row-level security rules in `schema.sql` let it insert data rows, read everything and flip the demo switch, nothing else.

**Check:**
- [ ] The run says it succeeded.
- [ ] **Table Editor** shows `desk_events`, `room_env`, `link_stats`, `photo_checks` and `settings`.
- [ ] `settings` has one row: `id 1`, `demo_mode false`.

A free Supabase project may be paused if nobody uses it for a long time ([`problems.md`](../team/problems.md) F11), so run the system regularly once it works.

## 3.3 Discord: the warning message

The gateway posts one message to a Discord channel when a desk has been away for 20 minutes. It uses a **webhook**: one secret URL that lets the gateway post to that channel. **Everyone who can read the channel** sees the warning, which is why everyone on the team joins it.

Why Discord and not LINE: the plan was a LINE Official Account until 18 Nov 2026. A Discord webhook needs no Official Account, has no monthly message quota, and is just one URL. The cost: most Thai students check LINE more often than Discord, so turn on notifications for the channel.

**Do:**
1. Make a Discord server for the project (or use the team's), with a text channel for the warnings, e.g. `#desk-warnings`.
2. **Server Settings → Integrations → Webhooks → New Webhook**, pick that channel, then **Copy Webhook URL**. Paste it into `DISCORD_WEBHOOK_URL` in `firmware/gateway/secrets.h`. It is a secret: anyone who has it can post in the channel, so never commit it or paste it in a chat.
3. Right-click the channel → **Invite People** → **Edit invite link**, set it to never expire, and copy the link (it looks like `https://discord.gg/…`). It goes into the dashboard in step 3.6.
4. Every team member joins the server with that link and sets the channel's notifications to **All Messages**.

**Check:** everyone can see the channel, and it is not muted on their phone.

There is no monthly quota, only a short-term rate limit (a few posts every few seconds per webhook). The gateway waits and retries if it ever hits it ([`problems.md`](../team/problems.md) R9).

## 3.4 Claude API: the photo check

When a desk has been empty for 2 minutes, the gateway sends one desk photo to the Claude API, which answers `empty`, `person` or `items_only`. The photo is never stored.

**Do:**
1. Go to console.anthropic.com → **API Keys** → **Create key**. Copy it into `ANTHROPIC_API_KEY` in `firmware/gateway/secrets.h`.
2. Check the account can make requests (it needs usage available; [`problems.md`](../team/problems.md) F14).
3. The model is set in [`firmware/gateway/config.h`](../../firmware/gateway/config.h) as `VISION_MODEL`: `claude-opus-5-5`. The comment beside it names `claude-haiku-5-5` as the cheaper option if cost matters.

**Check:** the key is in the file. Whether it works shows up in step 7.10 (`[vision] … HTTP 200`).

## 3.5 Finish the gateway's `secrets.h`

**Do:** open `firmware/gateway/secrets.h` and check every line has a real value:

- [ ] `WIFI_SSID`, `WIFI_PASS` (step 3.1)
- [ ] `SUPABASE_URL`, `SUPABASE_ANON_KEY` (step 3.2)
- [ ] `DISCORD_WEBHOOK_URL` (step 3.3)
- [ ] `ANTHROPIC_API_KEY` (step 3.4)
- [ ] `OTA_PASSWORD` (step 2.5), or the line deleted

**Check:** `python firmware/flash.py gateway --check` still compiles, and `git status` does not list `secrets.h`.

If a key is ever committed by mistake, tell the team and **rotate it** (make a new one and delete the old). Deleting the commit is not enough once it has been pushed.

## 3.6 Fill in the dashboard's `config.js`

**Do:**
1. Copy [`dashboard/config.example.js`](../../dashboard/config.example.js) to `dashboard/config.js` (same folder). `config.js` is in `.gitignore`, like `secrets.h`.
2. Fill in:
   - `supabaseUrl` and `supabaseAnonKey`: the same Project URL and **anon** key as step 3.2
   - `discordInviteUrl`: the invite link from step 3.3
   - `room`: the room's name as it should appear on the page
   - `desks`: one entry per node; `id` is the `NODE_ID` in [`firmware/node/config.h`](../../firmware/node/config.h) (1 = D01, 2 = D02). The example already lists both.
   - `co2Warn`: the CO₂ level (ppm) shown as "air the room"; 1000 is the example's value.

**Check:** `git status` does not list `dashboard/config.js`. You open the page in Part 8.

**Check (for the whole part):**
- [ ] Both boards' `secrets.h` have the hotspot; the gateway's has all keys.
- [ ] `config.js` is filled in.
- [ ] Everyone has joined the Discord warnings channel.

---

[← Part 2](02-software.md) · Next: [Part 4 · Soldering →](04-soldering.md)
