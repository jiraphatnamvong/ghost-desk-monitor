# Live dashboard

The device's own web page (course requirement M5). It reads what the gateway writes to Supabase and shows it live. It is one static page: no build step, no server of its own, no login.

| Address | Who it's for | What it shows |
|---|---|---|
| `./` | anyone | Every desk (free, in use, away with a countdown, no signal) and the room's CO₂, temperature, humidity, light and sound |
| `./?desk=1` | a student who scans a desk's QR code | That one desk, what happens next, and the button to join the Discord warnings channel |
| `./?view=staff` | library staff, the team | Belongings to collect, desks that stopped reporting, the room, and the **demo-mode switch** |
| `./?view=cards` | the team, once | Printable desk cards with the two QR codes |

New desk rows and the demo switch arrive instantly over Supabase Realtime; the room reading refreshes every 30 s (the gateway posts one a minute).

## Set it up

1. Run `cloud/schema.sql` in Supabase first (build guide, cloud part).
2. Copy `config.example.js` to `config.js` in this folder and fill in:
   - `supabaseUrl` and `supabaseAnonKey`: Supabase → Project Settings → API. The **anon** key only; it is meant to be public and the database rules let it read rows and flip the demo switch, nothing else.
   - `discordInviteUrl`: an invite link to the Discord warnings channel (right-click the channel → Invite People → set it to never expire → Copy; looks like `https://discord.gg/…`). Empty hides the button and the second QR code.
   - `desks`: one entry per node, `id` = the `NODE_ID` in `firmware/node/config.h`.
3. Open `index.html` in a browser. It works straight from the file for checking on your own laptop.

`config.js` is in `.gitignore`, like `secrets.h`.

## Put it online (needed for the QR codes)

Phones can only open the QR codes if the page is on the internet. It's hosted on **Vercel**, built from the repository (private repos work):

1. vercel.com → **Add New → Project** → import the GitHub repository. Set **Root Directory** to `dashboard`. Leave Framework Preset as **Other**; [`vercel.json`](vercel.json) sets the rest.
2. Before the first deploy, under **Environment Variables**, add `SUPABASE_URL` and `SUPABASE_ANON_KEY` (Supabase → Project Settings → API), and optionally `DISCORD_INVITE_URL`, `ROOM_NAME` and `DESKS` (JSON, e.g. `[{"id":1,"name":"D01"},{"id":2,"name":"D02"}]`).
3. **Deploy.** The build runs [`build-config.mjs`](build-config.mjs), which writes `config.js` from those variables, since `config.js` isn't in git. The page lands at the project's address (ours: `https://ghost-desk-monitor.vercel.app`), and every push to `main` redeploys it.

Changed a variable? Redeploy (Deployments → ⋯ → Redeploy): `config.js` is only written at build time.

Then open the hosted address with `?view=cards` and print the cards **from there**, so the codes point at the hosted page.

## Check it works

With the gateway running, sit at a desk: within about a minute its cell turns **In use** here, with no reload. On the staff view, the demo switch flips the gateway's timers within 10 s (its Serial Monitor prints `[settings] demo_mode -> on`).

If the page says it can't read the database: check `config.js`, and that `schema.sql` ran (Table Editor shows `desk_events`, `room_env`, `settings`).
