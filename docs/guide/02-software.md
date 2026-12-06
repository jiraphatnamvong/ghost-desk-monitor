> Part 2 of 14 · produces: a laptop that compiles and uploads both sketches, the repo cloned, `secrets.h` files made · about 1 h

# 2. Software

Every team member does this part on their own laptop. Nothing here needs a board until step 2.6.

## 2.1 Install Arduino IDE 2

**Do:** install **Arduino IDE 2** from arduino.cc. You need it even if you upload with the script in step 2.6: the script uses the command-line tool that ships inside the IDE, and you watch the boards in the IDE's Serial Monitor.

**Check:** the IDE opens.

## 2.2 Install the ESP32 boards

**Do:**
1. Open **Tools → Board → Boards Manager**, search `esp32`, and install **esp32 by Espressif Systems**, version **3.3.x**. The firmware was built against **3.3.12**; 2.x will not compile it.
2. If esp32 is not listed: **File → Preferences → Additional boards manager URLs**, paste `https://espressif.github.io/arduino-esp32/package_esp32_index.json`, click OK, then search again.

**Check:** Tools → Board → esp32 lists both **DFRobot Firebeetle 2 ESP32-S3** and **ESP32S3 Dev Module**.

## 2.3 Install the libraries

**Do:** open **Tools → Manage Libraries** and install exactly these three:

- [ ] **MyLD2410** by Iavor Veltchev (not the older `ld2410` library: it cannot read the radar's engineering mode)
- [ ] **VL53L1X** by **Pololu** (not the SparkFun one)
- [ ] **ArduinoJson** by Benoit Blanchon, version 7.x

**Check:** all three say INSTALLED.

You do **not** need ESP32Servo, a BH1750 library or a Sensirion SCD4x library, even though older plans list them: the node drives the servo with the ESP32's own PWM, and the gateway talks to its two I²C sensors with its own small drivers ([`firmware/gateway/room.cpp`](../../firmware/gateway/room.cpp)).

One more library comes later, only if you need it, as a .zip (**Sketch → Include Library → Add .ZIP Library**):

| Library | When |
|---|---|
| DFRobot_AXP313A | only if the node's camera fails on a V1.0 FireBeetle (step 7.2) |

The presence model (Part 11) needs no library: `ml/train.py` writes its weights as a C header into the node's sketch. Training it needs Python with `numpy` and `pyserial` (step 2.4).

## 2.4 Python, Git and the repo

**Do:**
1. Install **Python 3.10+** and **Git**. The firmware scripts use the standard library only; the AI pipeline in `ml/` (Part 11) also needs `python -m pip install numpy pyserial`.
2. Accept the GitHub invitation to the dev repo, then set your Git identity once. Use the email on your GitHub account, or your commits are not linked to you (M8 counts them):
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your-github-email@example.com"
   ```
3. Clone the dev repo and go into it:
   ```bash
   git clone https://github.com/jiraphatnamvong/ghost-desk-monitor-dev.git
   cd ghost-desk-monitor-dev
   ```

**Check:** `python --version` prints 3.x, and the folder has `firmware/`, `cloud/`, `dashboard/` and `docs/`.

There are two repos: this private **dev** repo for day-to-day work, and the professor's **submission** repo where each member commits their own finished part. Never push the dev repo's `main` to the submission repo. The daily Git workflow and the two-repo commands are in the repo [`README.md`](../../README.md#daily-git-workflow); Part 14 covers the submission.

## 2.5 Make the secrets files

Wi-Fi passwords and keys live in `secrets.h`, which Git never commits (`.gitignore` blocks it).

**Do:**
1. In File Explorer, switch on **View → Show → File name extensions**. Without it, Windows hides `.txt` and you end up with `secrets.h.txt`.
2. Copy `secrets.h.example` and rename the copy to `secrets.h` in both folders:
   - [ ] [`firmware/node/`](../../firmware/node/secrets.h.example): `WIFI_SSID`, `WIFI_PASS`, `OTA_PASSWORD`
   - [ ] [`firmware/gateway/`](../../firmware/gateway/secrets.h.example): the same three, plus `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `DISCORD_WEBHOOK_URL`, `ANTHROPIC_API_KEY`
3. Leave the values as they are for now. Part 3 picks the hotspot (step 3.1) and makes the keys.
4. `OTA_PASSWORD` turns on updates over Wi-Fi (E6, step 11.6). Choose one password for the team and put the same one in both files, or delete the line to turn it off.

**Check:** `git status` does **not** list either `secrets.h`. Never open someone else's `secrets.h` in a screen share or a chat.

## 2.6 Compile with `flash.py`

[`firmware/flash.py`](../../firmware/flash.py) compiles and uploads any sketch with the right board settings, read from the `sketch.yaml` in each sketch folder, so nobody touches the Tools menu. Run it from the repo folder:

| Command | What it does |
|---|---|
| `python firmware/flash.py --list` | every sketch and its board |
| `python firmware/flash.py node` | compile and upload the desk node (FireBeetle 2) |
| `python firmware/flash.py gateway` | compile and upload the gateway (Waveshare) |
| `python firmware/flash.py 04` | device test 04 (any unique part of a sketch name works: `01` … `09`) |
| `... --port COM7` | pick the port yourself (needed when more than one board is plugged in) |
| `... --check` | compile only, no board needed |
| `... --clean` | rebuild from scratch, when a compile fails with an odd linker error or a "file is being used by another process" error |

**Do:**
```bash
python firmware/flash.py node --check
python firmware/flash.py gateway --check
```

**Check:** each run starts with lines like
```
Sketch: firmware\node
Board:  FireBeetle 2 ESP32-S3 (node)
FQBN:   esp32:esp32:dfrobot_firebeetle2_esp32s3:FlashSize=16M,PSRAM=opi,CDCOnBoot=cdc,PartitionScheme=fatflash
```
and the compile ends without an error. The first compile takes several minutes.

**If it fails:**
- `Can't find arduino-cli. Install Arduino IDE 2 (it ships one), or set ARDUINO_CLI to its path.`: Arduino IDE 2 is not installed in the usual place.
- `node needs secrets.h: copy secrets.h.example beside it and fill it in …`: step 2.5 is not done for that folder.
- An error naming `MyLD2410.h`, `VL53L1X.h` or `ArduinoJson.h`: a library from step 2.3 is missing.
- `python` not found: on some Windows installs the command is `py`.

When you upload for real (Part 7): plug in **one board at a time** and the script finds its port; **close the Serial Monitor first**, because it holds the port. When it finishes it prints `Uploaded. Open the Serial Monitor in Arduino IDE (115200 baud, New Line) and press RST to see it start.`

## 2.7 Uploading from the IDE instead

The IDE does **not** read `sketch.yaml`. If you upload from the IDE (including over Wi-Fi in step 11.6), set these under **Tools** the first time you open each sketch; the IDE then remembers them for that sketch on your laptop.

| Setting | Node (FireBeetle 2) | Gateway (Waveshare) |
|---|---|---|
| Board | DFRobot Firebeetle 2 ESP32-S3 | ESP32S3 Dev Module |
| Flash Size | 16MB | 8MB |
| PSRAM | OPI PSRAM | OPI PSRAM |
| USB CDC On Boot | Enabled | Enabled |
| Partition Scheme | 16M Flash (2MB APP/12.5MB FATFS) | 8M with spiffs (3MB APP/1.5MB SPIFFS) |
| Port | the COM port that appears when you plug the board in | two appear for its one USB-C cable: use the ESP32-S3's own (below) |

**Tip:** keep one IDE window for the node and another for the gateway. Each window keeps its own board settings and its own Serial Monitor, which is also how you watch both boards at once.

**Do:** File → Open → the `.ino` file (the other files in the folder open as tabs). Click **Upload** (→). After uploading, press **RST** once to see the start-up messages.

**If it fails:** it hangs at `Connecting…` or says `Failed to connect`: hold **BOOT**, tap **RST**, release **BOOT**, then upload again.

## 2.8 The Serial Monitor

**Do:** Tools → Serial Monitor. Set **115200 baud** and line ending **New Line**.

- Close it before `flash.py` uploads, and open it again afterwards.
- If it goes blank after a reset, close and reopen it: the USB port reconnects.
- **The Waveshare's two COM ports:** its one USB-C port goes through an on-board hub to the ESP32-S3's own USB and to a CH343 USB-to-serial chip, so Windows shows two COM ports. Uploading works on either; the sketches print **only on the ESP32-S3's own port**. If the Serial Monitor stays blank, pick the other one. `flash.py` picks the right one and prints it (`Port: COM… (use this port in the Serial Monitor too)`).

**Check (for the whole part):**
- [ ] Both `--check` compiles pass.
- [ ] You know which window and which port belongs to which board.

---

[← Part 1](01-parts-and-tools.md) · Next: [Part 3 · Cloud and hotspot →](03-cloud.md)
