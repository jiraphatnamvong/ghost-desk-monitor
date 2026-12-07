"""Compile and upload a Ghost-Desk sketch with the right board settings, without touching the Tools menu.

    python firmware/flash.py node            the desk node      (FireBeetle 2)
    python firmware/flash.py gateway         the gateway        (Waveshare)
    python firmware/flash.py 04              device test 04     (any unique part of a sketch name works)
    python firmware/flash.py 04 --port COM7  pick the port yourself
    python firmware/flash.py 04 --check      compile only, no board needed
    python firmware/flash.py 04 --clean      rebuild from scratch (when a compile fails with an odd linker error)
    python firmware/flash.py --list          every sketch and its board
    python firmware/flash.py node --ota      upload over Wi-Fi (OTA) instead of USB: node or gateway, same hotspot
    python firmware/flash.py node --ota 172.20.10.13   ... to this address, when the board's name doesn't resolve

Each sketch folder holds a sketch.yaml naming its board and settings (flash size, PSRAM, partition, USB CDC).
This script reads it and runs the Arduino command-line tool that ships inside Arduino IDE 2, with the same
libraries and boards as the IDE. Plug in one board at a time and the port is found for you.
Close the IDE's Serial Monitor before uploading (it holds the port), then open it again to watch the output:
115200 baud, line ending New Line. Python 3 standard library only.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FIRMWARE = Path(__file__).resolve().parent

BOARD_NAME = {
    "dfrobot_firebeetle2_esp32s3": "FireBeetle 2 ESP32-S3 (node)",
    "esp32s3": "Waveshare ESP32-S3-DEV-KIT-N8R8 (gateway)",
}


def sketches():
    found = []
    for yaml in sorted(FIRMWARE.rglob("sketch.yaml")):
        folder = yaml.parent
        if (folder / f"{folder.name}.ino").exists():
            found.append(folder)
    return found


def fqbn_of(folder):
    match = re.search(r"^default_fqbn:\s*(\S+)", (folder / "sketch.yaml").read_text(encoding="utf-8"), re.M)
    if not match:
        sys.exit(f"{folder / 'sketch.yaml'} has no default_fqbn line")
    return match.group(1)


def board_of(fqbn):
    board_id = fqbn.split(":")[2]
    return BOARD_NAME.get(board_id, board_id)


def pick(name):
    folders = sketches()
    exact = [f for f in folders if f.name == name or str(f.relative_to(FIRMWARE)).replace("\\", "/") == name.strip("/")]
    if exact:
        return exact[0]
    # "04" matches 04_node_tof, "radar" matches 03_node_radar, "gw" matches 06_gw_board … 09_gw_mic (then it asks)
    hits = [f for f in folders if f.name.startswith(name + "_") or f.name == name or name in f.name]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        sys.exit(f"No sketch matches '{name}'. Run with --list to see them all.")
    sys.exit(f"'{name}' matches {len(hits)} sketches: {', '.join(h.name for h in hits)}. Use a longer name.")


def find_cli():
    if os.environ.get("ARDUINO_CLI"):
        return os.environ["ARDUINO_CLI"]
    on_path = shutil.which("arduino-cli")
    if on_path:
        return on_path
    home = Path.home()
    bundled = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe",
        Path("C:/Program Files/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe"),
        Path("/Applications/Arduino IDE.app/Contents/Resources/app/lib/backend/resources/arduino-cli"),
        home / "Applications/Arduino IDE.app/Contents/Resources/app/lib/backend/resources/arduino-cli",
    ]
    for path in bundled:
        if path.is_file():
            return str(path)
    sys.exit("Can't find arduino-cli. Install Arduino IDE 2 (it ships one), or set ARDUINO_CLI to its path.")


def cli_base(cli):
    # the IDE keeps its own config (boards URL, library folder); reuse it so both see the same things
    config = Path.home() / ".arduinoIDE" / "arduino-cli.yaml"
    return [cli, "--config-file", str(config)] if config.is_file() else [cli]


ESPRESSIF_USB = "0x303a"  # USB vendor ID of the ESP32-S3's own USB port


def find_port(base):
    """The one board's port. A FireBeetle shows one COM port. The Waveshare shows two for its one USB-C cable (its
    on-board hub carries the ESP32-S3's own USB and a CH343 USB-serial chip): pick the ESP32-S3's own, because with
    USB CDC On Boot the sketch prints there, so the Serial Monitor needs that port too."""
    out = subprocess.run(base + ["board", "list", "--format", "json"], capture_output=True, text=True)
    try:
        ports = json.loads(out.stdout or "{}").get("detected_ports", [])
    except json.JSONDecodeError:
        ports = []
    serial = [(p["port"]["address"], p["port"].get("properties", {}).get("vid", "").lower())
              for p in ports if p.get("port", {}).get("protocol") == "serial"]
    if len(serial) == 1:
        return serial[0][0]
    if not serial:
        sys.exit("No board found. Plug it in with a USB-C cable that carries data (some charge-only cables don't), "
                 "then try again. Still nothing: hold BOOT, tap RST, release BOOT.")
    own = [address for address, vid in serial if vid == ESPRESSIF_USB]
    if len(own) == 1:
        return own[0]
    sys.exit(f"More than one board is plugged in ({', '.join(a for a, _ in serial)}). Unplug all but one, or add --port COMx.")


def find_espota():
    """espota ships with the esp32 core that Arduino IDE installed; take the newest version."""
    roots = [Path(os.environ.get("LOCALAPPDATA", "")) / "Arduino15", Path.home() / ".arduino15",
             Path.home() / "Library/Arduino15"]
    found = []
    for root in roots:
        found += sorted((root / "packages/esp32/hardware/esp32").glob("*/tools/espota.exe" if os.name == "nt" else "*/tools/espota.py"))
    if not found:
        sys.exit("Can't find espota (it comes with the esp32 boards package): install esp32 in Arduino IDE's Boards Manager.")
    tool = found[-1]
    return [str(tool)] if tool.suffix == ".exe" else [sys.executable, str(tool)]


def ota_target(folder):
    """The name the board announces on the hotspot (mDNS): ghost-desk-d01 for node 1, ghost-desk-gateway."""
    if folder.name == "gateway":
        return "ghost-desk-gateway.local"
    if folder.name == "node":
        match = re.search(r"^#define\s+NODE_ID\s+(\d+)", (folder / "config.h").read_text(encoding="utf-8"), re.M)
        return f"ghost-desk-d{int(match.group(1)):02d}.local"
    sys.exit("--ota works for the node and the gateway; device tests are uploaded over USB.")


def ota_password(folder):
    """Read from the sketch's own secrets.h, so the password never appears in a command line you type or in git."""
    secrets = folder / "secrets.h"
    match = re.search(r'^#define\s+OTA_PASSWORD\s+"([^"]*)"', secrets.read_text(encoding="utf-8"), re.M) if secrets.exists() else None
    if not match:
        sys.exit(f"No OTA_PASSWORD in {secrets.relative_to(FIRMWARE.parent)}: add #define OTA_PASSWORD \"...\", "
                 "upload once over USB, and from then on --ota works.")
    return match.group(1)


def upload_ota(base, fqbn, folder, clean, host):
    host = host or ota_target(folder)
    password = ota_password(folder)
    build = FIRMWARE.parent / ".build" / folder.name
    command = base + ["compile", "--fqbn", fqbn, "--output-dir", str(build)] + (["--clean"] if clean else []) + [str(folder)]
    print(f"Target: {host} over Wi-Fi (port 3232)\n", flush=True)
    if subprocess.run(command).returncode != 0:
        sys.exit(1)
    image = build / f"{folder.name}.ino.bin"
    result = subprocess.run(find_espota() + ["-i", host, "-p", "3232", "-a", password, "-f", str(image), "-r"])
    if result.returncode != 0:
        sys.exit(f"\nOTA upload failed. Is the board on the same hotspot as this laptop and running firmware with OTA on "
                 f"(its Serial Monitor prints '[ota] ready')? If the name doesn't resolve, pass its IP: --ota 172.20.10.x")
    print(f"\nUploaded over Wi-Fi to {host}. The board restarts by itself.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("sketch", nargs="?", help="sketch name or part of it: node, gateway, 04 ...")
    parser.add_argument("--port", help="upload port, e.g. COM7 or /dev/ttyACM0 (found for you when one board is plugged in)")
    parser.add_argument("--check", action="store_true", help="compile only; no board needed")
    parser.add_argument("--clean", action="store_true",
                        help="rebuild from scratch; try it when a compile fails with an odd linker or 'file in use' error")
    parser.add_argument("--list", action="store_true", help="list every sketch and its board")
    parser.add_argument("--ota", nargs="?", const="", metavar="HOST",
                        help="upload over Wi-Fi to the node or gateway (OTA); optionally give its IP address")
    args = parser.parse_args()

    if args.list or not args.sketch:
        for folder in sketches():
            print(f"  {str(folder.relative_to(FIRMWARE)).replace(chr(92), '/'):32} {board_of(fqbn_of(folder))}")
        if not args.sketch:
            print("\nUsage: python firmware/flash.py <sketch> [--port COMx] [--check]")
        return

    folder = pick(args.sketch)
    fqbn = fqbn_of(folder)
    if (folder / "secrets.h.example").exists() and not (folder / "secrets.h").exists():
        sys.exit(f"{folder.name} needs secrets.h: copy secrets.h.example beside it and fill it in (build guide, Part 2).")

    base = cli_base(find_cli())
    print(f"Sketch: {folder.relative_to(FIRMWARE.parent)}\nBoard:  {board_of(fqbn)}\nFQBN:   {fqbn}")
    if args.ota is not None and not args.check:
        upload_ota(base, fqbn, folder, args.clean, args.ota)
        return
    command = base + ["compile", "--fqbn", fqbn] + (["--clean"] if args.clean else [])
    if not args.check:
        port = args.port or find_port(base)
        print(f"Port:   {port}  (use this port in the Serial Monitor too)")
        command += ["--upload", "--port", port]
    print(flush=True)
    result = subprocess.run(command + [str(folder)])
    if result.returncode != 0:
        sys.exit(result.returncode)
    if not args.check:
        print("\nUploaded. Open the Serial Monitor in Arduino IDE (115200 baud, New Line) and press RST to see it start.")


if __name__ == "__main__":
    main()
