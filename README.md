# Ghost-Desk Monitor (dev)

The team's private working repo: firmware, cloud, dashboard, build guide and website. This page covers how to set up and how to work in it.

- **To build the project:** follow the [build guide](docs/guide/README.md) from Part 1. It goes from an empty table to a measured, presented project.
- **What the project is and why:** [`docs/strategy.md`](docs/strategy.md) and the public site in [`site/`](site), live at https://ghost-desk-monitor-site.vercel.app (its AI and Prototyping pages explain the two AIs and the physical build).
- **Where things stand (6 Dec 2026):** feature freeze passed (30 Nov). Both node towers (D01, D02) are built with their prism signs; the gateway is still on a bare breadboard (a size B parcel box is planned 6–7 Dec). The node's AI was retrained on the D01 tower on 5 Dec (live test 39/39) and the gateway now uses its score. Still to do: the 24 h run (starts 6 Dec), metrics, robustness tests and the two-node test (7 Dec); final talk and submission Tue 8 Dec (submit by 23:59). The slide deck and script are in [`presentation/`](presentation).

## Repo map

| Folder | What's inside |
|---|---|
| [`firmware/node`](firmware/node) | Desk node sketch (FireBeetle 2 ESP32-S3) |
| [`firmware/gateway`](firmware/gateway) | Gateway sketch (Waveshare ESP32-S3-DEV-KIT-N8R8) |
| [`firmware/device-tests`](firmware/device-tests) | Nine one-device tests (`01` → `09`) that say PASS or FAIL. Only for when the firmware reports a part as FAIL |
| [`firmware/flash.py`](firmware/flash.py) | Compiles and uploads any sketch with its board settings from its `sketch.yaml` |
| [`firmware/check-protocol.sh`](firmware/check-protocol.sh) | Checks the two `protocol.h` copies match |
| [`ml`](ml) | The node's presence AI: record labelled data, train, compare with the baseline, write the model for the node ([`ml/README.md`](ml/README.md)) |
| [`cloud/schema.sql`](cloud/schema.sql) · [`cloud/metrics.sql`](cloud/metrics.sql) | Supabase tables · the SQL that turns them into the report's numbers |
| [`dashboard`](dashboard) | The live web page (M5), at https://ghost-desk-monitor.vercel.app: room map, a page per desk for the QR codes, staff view with the demo switch, printable desk cards |
| [`presentation`](presentation) | The final talk: `ghost-desk-final.pdf` (Thai deck, 13 slides, about 7 min with a live demo) and `script.md` (English and Thai script) |
| [`docs/guide`](docs/guide) | The build guide, from nothing to done |
| [`docs/wiring`](docs/wiring) | The wiring diagrams (SVG and PNG) and the script that draws them |
| [`docs/desk-setup`](docs/desk-setup) | Where the parts stand on the desk, the node tower and the prism sign: interactive figures, an A4 drawing sheet, the printable prism net and the print pack (QR desk cards, camera notice) |
| [`docs/team`](docs/team) | Team-only documents: grading status, build plan, problems, equipment and budget, purchase orders, report draft |
| [`docs/strategy.md`](docs/strategy.md) | The project strategy on one page |
| [`site`](site) | Public website (Next.js 16, static export, English), live at https://ghost-desk-monitor-site.vercel.app |
| [`.github/workflows`](.github/workflows) | CI: builds the site on every push to `main` that touches `site/` or the diagrams |

## First-time setup

### 1. Git

Accept the repo invitation on GitHub, then set your identity once. Use the email on your GitHub account, or your commits won't be linked to you:

```bash
git config --global user.name "Your Name"
git config --global user.email "your-github-email@example.com"
```

Clone the repo:

```bash
git clone https://github.com/jiraphatnamvong/ghost-desk-monitor-dev.git
cd ghost-desk-monitor-dev
```

### 2. Firmware (Arduino IDE)

1. Install **Arduino IDE 2**.
2. Boards Manager: install **esp32 by Espressif Systems 3.3.x** (built against 3.3.12; 2.x won't compile).
3. Library Manager: install **MyLD2410** (Iavor Veltchev), **VL53L1X** (Pololu, not SparkFun) and **ArduinoJson 7.x** (Benoit Blanchon).
4. Copy `secrets.h.example` to `secrets.h` in `firmware/node/` and `firmware/gateway/`, and fill in your values.
5. Upload with `python firmware/flash.py <sketch>` (for example `node`, `gateway`, `04`; `--list` shows them all). Each sketch folder has a `sketch.yaml` with its board and settings, and the script uses the command-line tool inside Arduino IDE 2, so there's nothing to set in the Tools menu and the port is found for you (one board plugged in at a time; close the Serial Monitor while it uploads). Add `--check` to compile without a board.

   **Uploading from the IDE instead:** it doesn't read `sketch.yaml`, so set these under **Tools** the first time you open each sketch (the IDE then remembers them for that sketch on your laptop). Keep one IDE window for node sketches and one for gateway sketches:

   | Setting | Node | Gateway |
   |---|---|---|
   | Board | DFRobot Firebeetle 2 ESP32-S3 | ESP32S3 Dev Module |
   | Flash Size | 16MB | 8MB |
   | PSRAM | OPI PSRAM | OPI PSRAM |
   | USB CDC On Boot | Enabled | Enabled |
   | Partition Scheme | 16M Flash (2MB APP/12.5MB FATFS) | 8M with spiffs (3MB APP/1.5MB SPIFFS) |

   The Waveshare's one USB-C port shows up as **two** COM ports (an on-board hub: the ESP32-S3's own USB plus a USB-serial chip). The sketches print only on the ESP32-S3's own one; `flash.py` picks it.

   Serial Monitor: 115200 baud, line ending New Line.

Optional library, added as a .zip (Sketch → Include Library → Add .ZIP Library):

- **DFRobot_AXP313A**: only for a V1.0 FireBeetle whose camera fails to start. Also set `USE_AXP313A 1` in `firmware/node/config.h`.

The presence AI needs no library: `ml/train.py` writes the model into `firmware/node/presence_model.h`. Without that file the node sends no score and the gateway uses its built-in baseline rule. `USE_NODE_AI` in `firmware/gateway/config.h` decides whether the gateway uses the score. It has been 1 since 5 Dec 2026 (the model was retrained on the finished D01 tower); set it to 0 to fall back to the if-else baseline.

The [build guide](docs/guide/README.md) walks through all of this step by step, including the hardware.

### 3. Dashboard

Copy `dashboard/config.example.js` to `dashboard/config.js` and fill it in; see [`dashboard/README.md`](dashboard/README.md).

### 4. Website

Needs **Node.js 22** (the same version as CI).

```bash
cd site
npm ci
npm run dev
```

Then open http://localhost:3000. Before you push site changes, run `npm run lint` and `npm run build`. CI runs the build too.

### 5. Tools for the helper scripts

- **Python 3** (standard library only) for `firmware/flash.py` and `docs/wiring/draw_wiring.py`. The `ml/` scripts need Python 3.10+ with `numpy` and `pyserial` (`python -m pip install numpy pyserial`). If Chrome or Edge is installed, `draw_wiring.py` also writes the PNGs.
- **A POSIX shell** for `firmware/check-protocol.sh`. Git Bash works on Windows.

## Daily Git workflow

Everyone works on `main` and pushes straight to it.

```bash
git pull --rebase          # 1. get the latest before you start
# ...edit, build, test...
git status                 # 2. check what changed (secrets.h must never appear)
git add <files>            # 3. stage only the files you mean to commit
git commit -m "feat(node): read LD2410 frames over UART"
git push                   # 4. if it's rejected, run git pull --rebase, then push again
```

- **Commit messages** follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/): `type(scope): what changed`. Types used here: `feat`, `fix`, `refactor`, `docs`, `chore`, `ci`. Scopes: `node`, `gateway`, `tests` (or `firmware` for all three), `cloud`, `dashboard`, `guide`, `wiring`, `site`, `team`, `order`, `readme`.
- **One change per commit.** Firmware, site and docs edits usually go in separate commits.
- **Pull before you edit a shared file.** This matters most for `pins.h`, `protocol.h` and `docs/team/*.md`.
- **Never force-push `main`.**

### Two repos: dev and submission

| Repo | Who sees it | What goes there |
|---|---|---|
| `ghost-desk-monitor-dev` (this one) | The team | All day-to-day work |
| [`ghost-desk-monitor`](https://github.com/jiraphatnamvong/ghost-desk-monitor) | The professor | Each member commits their own finished part |

Never push this repo's `main` to the submission repo. Its history is kept clean, so each member's contributions stay readable.

To work on both from one folder, add the submission repo as a second remote and give it its own local branch:

```bash
git remote add submit https://github.com/jiraphatnamvong/ghost-desk-monitor.git
git fetch submit
git switch -c submit --track submit/main
```

Then push each branch to its own repo. Run `git status` first to check which branch you're on:

```bash
git switch main && git push origin main             # dev work
git switch submit && git push submit submit:main    # submission work
```

To move a finished file across, switch to `submit` and run `git checkout main -- path/to/file`. Then commit it there as your own work.

## Common tasks

| Task | How |
|---|---|
| Upload a sketch | `python firmware/flash.py <sketch>` (`--list` shows them all, `--check` only compiles, `--port COMx` picks a port, `--ota` uploads the node or gateway over Wi-Fi once its `secrets.h` has `OTA_PASSWORD`). |
| Retrain the presence model | `python ml/record.py <label> <situation>` for each situation, `python ml/train.py`, read `ml/report.md`, `python firmware/flash.py node`, then set `USE_NODE_AI 1` in `firmware/gateway/config.h` and `python firmware/flash.py gateway` ([guide part 11](docs/guide/11-ai-model.md)). |
| Change a board setting (flash size, partition, PSRAM…) | Edit the `default_fqbn` line in that sketch's `sketch.yaml` (every sketch for the same board has the same line), and the settings tables in the build guide's [software part](docs/guide/02-software.md) and `firmware/device-tests/README.md` for IDE users. |
| Change a pin | Edit `firmware/*/pins.h` and the tables in `docs/wiring/draw_wiring.py`, then run `python docs/wiring/draw_wiring.py`. It redraws every wiring diagram (the website uses the same files) and stops with an error if they disagree with `pins.h`. Update the wire lists in the build guide's wiring parts and `site/lib/wiring.ts` to match. |
| Change the radio message | Edit **both** `firmware/node/protocol.h` and `firmware/gateway/protocol.h`, then run `sh firmware/check-protocol.sh`. Arduino builds each sketch from its own folder, so the file exists twice. |
| Tune the desk rule | Edit the thresholds in `firmware/gateway/config.h`, then upload the gateway again. |
| Add a second node | Set `NODE_ID 2` in `firmware/node/config.h`, upload, then put it back to `1` before committing. Each board keeps its own sign positions (set with `set <face> <us>` on its Serial Monitor), so `FACE_US` needs no change. |
| Set up the database | Paste `cloud/schema.sql` into the Supabase SQL editor. It's safe to run again after it changes. |
| Get the report's numbers | Paste the blocks of `cloud/metrics.sql` into the Supabase SQL editor, one at a time. |
| Update team status | Edit the Markdown in [`docs/team/`](docs/team) (grading, problems, build plan, equipment) and push. |
| Update the public site | See [`site/README.md`](site/README.md): parts in `site/lib/parts.ts`, wiring steps in `site/lib/wiring.ts`. |

## Secrets and private files

- **Never commit `secrets.h`.** `.gitignore` blocks it, but check `git status` anyway.
- In `gateway/secrets.h` and `dashboard/config.js`, use the Supabase **anon** key, never the `service_role` key. `dashboard/config.js` is gitignored too.
- Also kept out of Git, local only: `docs/course-brief/` and `docs/receipts/`.
- If a key gets committed by mistake, tell the team and **rotate the key** (make a new one and delete the old). Deleting the commit isn't enough once it's been pushed.

## CI

[`deploy-site.yml`](.github/workflows/deploy-site.yml) runs `npm ci` and `npm run build` in `site/` on every push to `main` that touches `site/` or the diagrams in `docs/wiring/svg/` (the site's Wiring page reads them). While this repo is private, the GitHub Pages deploy is skipped, so the run only checks that the site still builds. A red ✗ on a commit means the site build broke. The site itself is published by **Vercel** (project `ghost-desk-monitor-site`, Root Directory `site`) on every push to `main`, as is the dashboard (project for `dashboard/`).

## AI tools

Claude (Anthropic) was used to draft the strategy, the website, the dashboard, the firmware, the build guide and the formal documents. Each member lists any other tools in the final report (course brief section 4.6).
