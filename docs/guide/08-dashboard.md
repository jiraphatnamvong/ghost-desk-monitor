> Part 8 of 14 · produces: the live dashboard (M5) hosted on the internet, its four views checked, and a printed desk card on each desk · about 1 h

# 8. Dashboard

The dashboard is one static web page in [`dashboard/`](../../dashboard): no build step, no server of its own, no login. It reads what the gateway writes to Supabase. New desk rows and the demo switch arrive instantly over Supabase Realtime; the room reading refreshes every 30 s (the gateway posts one a minute). The details are in [`dashboard/README.md`](../../dashboard/README.md).

| Address | Who it is for | What it shows |
|---|---|---|
| `./` | anyone | every desk (free, in use, away with a countdown, no signal) and the room's CO₂, temperature, humidity, light and sound |
| `./?desk=1` | a student who scans a desk's QR code | that one desk, what happens next, and the button to join the Discord warnings channel |
| `./?view=staff` | library staff, the team | belongings to collect, desks not reporting, the room, the "Gateway to this screen" latency figure and the **demo-mode switch** |
| `./?view=cards` | the team, once | printable desk cards with two QR codes each |

You can do steps 8.1–8.3 as soon as Part 3 is done; the page simply shows "No data yet" until the gateway runs.

## 8.1 Open it on your laptop

**Do:** check `dashboard/config.js` exists and is filled in (step 3.6), then open `dashboard/index.html` in a browser. It works straight from the file for checking on your own laptop.

**Check:**
- [ ] The top right says **Live** (it says "Connecting…" for a moment first).
- [ ] The room view lists your desks (D01, D02) with "No data yet" or their state, and "The room" shows readings once the gateway has posted one.

**If it fails:**
- The page says **"Set up the dashboard"** and the top right says "Not set up": `config.js` is missing, or still has the example URL.
- "The Supabase library did not load: check the internet connection.": the page loads its two libraries from the internet.
- **"Can't read the database: … Check config.js and that cloud/schema.sql was run."**: wrong URL or key in `config.js`, or `schema.sql` not run.

## 8.2 Watch it react

**Do:** with the gateway and node running (Part 7), sit in the chair at D01 and stay.

**Check:**
- [ ] Within about a minute (the normal rule waits 60 s of presence), D01 turns **In use** with no reload, and the detail says "Someone is here · since …".
- [ ] Click D01: the desk page (`?desk=1`) shows the same state and what happens next.

The full cycle, quickly, is Part 9 with demo mode.

## 8.3 Check the staff view and the demo switch

**Do:** open `?view=staff` (the **Staff** link at the top).

**Check:**
- [ ] It has these sections: **Belongings to collect** ("Nothing to collect." for now), **Desks not reporting** ("Every desk is reporting."), the room readings, **Gateway to this screen** (the latency figure, used in Part 13) and **Demo mode**.
- [ ] Click **Turn demo mode on**. The gateway's Serial Monitor prints `[settings] demo_mode -> on` within 10 s, and `state` shows `demo=on`. The room view shows a "Demo mode" stamp.
- [ ] Click **Turn demo mode off**: `[settings] demo_mode -> off`.

Switch demo mode while the desks are free: a desk already away for longer than 30 s is released at once.

**If it fails:**
- "Could not change demo mode: …": the anon key may not update `settings`; run `schema.sql` again (it is safe to re-run).
- The gateway does not follow the switch: someone typed `demo on` or `demo off` on its Serial Monitor, which overrides the switch until you type `demo auto` (it prints `[cmd] demo follows Supabase settings`).

## 8.4 Put it online

Phones can only open the QR codes if the page is on the internet.

**Do (Vercel):**
1. Sign in at vercel.com with GitHub, then **Add New → Project** and import the repository (a private one works).
2. **Root Directory:** `dashboard`. **Framework Preset:** Other.
3. **Environment Variables:** `SUPABASE_URL` and `SUPABASE_ANON_KEY` (the same values as in `config.js`), and `DISCORD_INVITE_URL` once the Discord channel exists (step 3.3).
4. **Deploy**, and share the address it gives with the team (ours is `https://ghost-desk-monitor.vercel.app`). Every push to `main` deploys again by itself.

`config.js` is not in Git (it is in `.gitignore`), so the build writes it from those variables ([`dashboard/build-config.mjs`](../../dashboard/build-config.mjs)). Changed a variable? Redeploy, because `config.js` is only written at build time.

The anon key is meant to be public, so hosting it is fine. It does mean anyone with the address can read the data and press the demo switch ([`problems.md`](../team/problems.md) F8).

**Check:**
- [ ] The hosted address opens on a phone using **mobile data** (not the hotspot), and says **Live**.

## 8.5 Print the desk cards

**Do:**
1. Open the **hosted** address with `?view=cards`. Print from there, not from the file on your laptop: the QR codes point at the address the page was opened from.
2. Click **Print the cards**. Cut along the rule.

**Check:** each card has the desk name, a QR code captioned "Is this desk free?" and, if `discordInviteUrl` is set, a second one captioned "Discord warnings", and the line "In use · Away · Free. Left for 30 minutes, the desk is released."

**If it fails:**
- The page warns "This page is opened from your computer, so phones can't reach these codes. Host it first …": you are on the local file or a local address. Use the hosted one.
- No Discord code on the card: `discordInviteUrl` is empty in `config.js` (`DISCORD_INVITE_URL` on Vercel).
- "The QR library did not load: check the internet connection."

## 8.6 Put the cards on the desks, and test them with a phone

**Do:**
1. Put each card at its own desk (D01's card at D01). Until it has its small stand next to the tower (step 10.7), tape it where people will see it.
2. With a phone on mobile data, scan the desk's code.

**Check:**
- [ ] The desk page opens and shows that desk's state.
- [ ] **Join the Discord channel for warnings** opens the invite to the Discord warnings channel.

**Check (for the whole part):**
- [ ] The dashboard is hosted and says **Live** on a phone.
- [ ] The demo switch reaches the gateway.
- [ ] Every desk has its own card.

---

[← Part 7](07-flash-and-first-run.md) · Next: [Part 9 · The desk rule →](09-desk-rule.md)
