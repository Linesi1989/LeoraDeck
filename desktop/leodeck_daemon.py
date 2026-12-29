#!/usr/bin/env python3
"""Background lifecycle manager for standalone LeoraDeck (`leoos-ctl deck start|status|stop|usb`)."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

STATE_FILE = Path.home() / ".cache/leoos/leodeck_state.json"


def _pid_alive(pid: int) -> bool:
    if pid <= 1:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _read_state() -> dict:
    if not STATE_FILE.is_file():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def get_status() -> dict:
    """Return running state of the background LeoraDeck server."""
    st = _read_state()
    pid = int(st.get("pid") or 0)
    if pid and _pid_alive(pid):
        return {"running": True, **st}
    return {"running": False, "msg": "LeoraDeck en segundo plano no está activo."}


def stop_background() -> dict:
    """Stop any running background LeoraDeck server cleanly (including orphaned `--serve` instances)."""
    st = _read_state()
    pid = int(st.get("pid") or 0)
    stopped = False
    if pid and _pid_alive(pid):
        try:
            os.kill(pid, signal.SIGTERM)
            for _ in range(15):
                if not _pid_alive(pid):
                    break
                time.sleep(0.1)
            stopped = True
        except OSError:
            pass
    # Clean up any orphaned leodeck_daemon --serve process holding the port
    try:
        r = subprocess.run(
            ["pkill", "-TERM", "-f", "leodeck_daemon.py --serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        if r.returncode == 0:
            stopped = True
            time.sleep(0.3)
    except (OSError, subprocess.SubprocessError):
        pass
    STATE_FILE.unlink(missing_ok=True)
    if not stopped:
        return {"ok": True, "stopped": False, "msg": "LeoraDeck no estaba en ejecución."}
    return {"ok": True, "stopped": True, "pid": pid or None, "msg": "LeoraDeck detenido."}


def attach_running_usb() -> dict:
    """Attach the currently running LeoraDeck instance to a USB-connected Android device via ADB reverse."""
    st = get_status()
    if not st.get("running"):
        return {"ok": False, "msg": "Inicia primero LeoraDeck con `leoos-ctl deck start`."}
    from ui_v6.leodeck_media import attach_usb_deck
    res = attach_usb_deck(int(st["port"]), str(st["token"]), open_browser=True)
    if res.get("ok"):
        st["usb"] = res
        STATE_FILE.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
    return res


def start_background(port: int = 8766) -> dict:
    """Ensure a detached LeoraDeck server is running and return its LAN + USB URLs."""
    cur = get_status()
    if cur.get("running"):
        return cur
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.unlink(missing_ok=True)
    cmd = [sys.executable, str(Path(__file__).resolve()), "--serve", str(int(port))]
    subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    for _ in range(30):
        time.sleep(0.15)
        st = get_status()
        if st.get("running"):
            return st
    return {"running": False, "msg": "No se pudo arrancar LeoraDeck en segundo plano."}


def _serve_forever(port: int) -> int:
    for p in ("/opt/leoos/share/leoos", str(Path.home() / ".local/share/leoos")):
        if Path(p).is_dir() and p not in sys.path:
            sys.path.insert(0, p)
    from ui_v6.leodeck_server import LeoDeckServer

    srv = LeoDeckServer()
    lan_url = srv.start(port=port, auto_usb=True)
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "pid": os.getpid(),
        "port": srv.port,
        "token": srv.token,
        "lan_url": lan_url,
        "usb": srv.usb_status,
    }
    STATE_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    stop_flag = {"stop": False}

    def _handle(_sig, _frame):
        stop_flag["stop"] = True

    signal.signal(signal.SIGTERM, _handle)
    signal.signal(signal.SIGINT, _handle)
    try:
        while not stop_flag["stop"]:
            time.sleep(0.4)
    finally:
        srv.stop()
        STATE_FILE.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--serve":
        raise SystemExit(_serve_forever(int(sys.argv[2])))
