#!/usr/bin/env python3
"""LeoraDeck Server — Turns any old Android/iOS phone into a wireless/USB Touch Stream Deck for LeoraOS."""
from __future__ import annotations

import http.server
import json
import os
import re
import secrets
import shutil
import subprocess
import threading
import urllib.parse
from datetime import datetime
from pathlib import Path

from ui_v6.cast_native import get_lan_ip
from ui_v6.leodeck_media import (
    adjust_volume,
    attach_usb_deck,
    get_mpris_now_playing,
    send_media_command,
)
from ui_v6.leodeck_ui import render_leodeck_html

_SAFE_APPS: dict[str, tuple[str, list[str]]] = {
    "musica": ("🎵 Leora Música", [str(Path.home() / ".local/bin/musica-mac")]),
    "leotv": ("📺 Leora TV", [str(Path.home() / ".local/bin/appletv-mac")]),
    "calendario": ("📅 Leora Calendario", [str(Path.home() / ".local/bin/calendario-mac")]),
    "notas": ("📝 Leora Notas", [str(Path.home() / ".local/bin/notas-mac")]),
    "mapas": ("🌍 Leora Mapas", [str(Path.home() / ".local/bin/mapas-mac")]),
    "fotos": ("🖼 Leora Fotos", [str(Path.home() / ".local/bin/fotos-mac")]),
    "quicktime": ("🎬 Leora Media", [str(Path.home() / ".local/bin/quicktime-mac")]),
    "finder": ("📁 Leora Archivos", [str(Path.home() / ".local/bin/finder-mac")]),
    "ajustes": ("⚙️ Leora Ajustes", [str(Path.home() / ".local/bin/ajustes-mac")]),
    "brave": ("🦁 Leora Web", [str(Path.home() / ".local/bin/leosafari")]),
}

_ICON_FILES: dict[str, str] = {
    "logo": "leoos-logo.svg",
    "musica": "leo-music.svg",
    "leotv": "leo-tv.svg",
    "calendario": "leo-calendar.svg",
    "notas": "leo-notes.svg",
    "mapas": "leo-maps.svg",
    "fotos": "leo-photos.svg",
    "quicktime": "leo-quicktime.svg",
    "finder": "leo-finder.svg",
    "ajustes": "leo-settings.svg",
    "brave": "leo-safari.svg",
    "aitana": "leo-ai.svg",
    "screenshot": "leo-preview.svg",
    "theme": "leo-weather.svg",
    "mic": "leo-voicememos.svg",
    "timer": "leo-timemachine.svg",
    "deck": "leo-shortcuts.svg",
    "apps": "leo-store.svg",
    "monitor": "leo-activity.svg",
}


def _resolve_icon_svg(name: str) -> bytes | None:
    """Resolve a whitelisted LeoraOS native SVG icon from the active LeoraOS icon theme."""
    fname = _ICON_FILES.get(str(name or "").strip().lower())
    if not fname:
        return None
    for base in (
        Path.home() / ".local/share/icons/LeoraOS/scalable/apps",
        Path.home() / ".local/share/icons/LeoOS/scalable/apps",
        Path("/opt/leoos/share/icons/LeoOS/scalable/apps"),
    ):
        p = base / fname
        if p.is_file():
            try:
                return p.read_bytes()
            except OSError:
                return None
    return None

_PROTECTED_PROCS = frozenset({
    "systemd", "init", "xorg", "kwin_x11", "plasmashell", "dbus-daemon", "pipewire",
    "pulseaudio", "sshd", "NetworkManager", "sddm", "leodeck",
})


def _current_volume_pct() -> int:
    if not shutil.which("pactl"):
        return 50
    try:
        out = subprocess.check_output(["pactl", "get-sink-volume", "@DEFAULT_SINK@"], text=True, stderr=subprocess.DEVNULL, timeout=1.5)
        m = re.search(r"(\d{1,3})%", out)
        return max(0, min(100, int(m.group(1)))) if m else 50
    except Exception:
        return 50


def get_system_stats() -> dict:
    """Return live CPU%, RAM, Temp, Disk, Battery, and Aitana/Ollama telemetry for LeoraDeck v2."""
    cpu_pct = 0.0
    ram_pct, ram_used_gb, ram_total_gb = 0.0, 0.0, 0.0
    temp_c = None
    disk_pct = 0.0
    bat_pct = None
    ollama_on = False
    aitana_on = False
    try:
        load1 = os.getloadavg()[0]
        cores = os.cpu_count() or 1
        cpu_pct = round(min(100.0, (load1 / cores) * 100.0), 1)
    except Exception:
        pass
    try:
        mem = {}
        for ln in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            parts = ln.split()
            if len(parts) >= 2:
                mem[parts[0].rstrip(":")] = int(parts[1])
        tot = mem.get("MemTotal", 0)
        avail = mem.get("MemAvailable", mem.get("MemFree", 0))
        if tot > 0:
            used = max(0, tot - avail)
            ram_pct = round((used / tot) * 100.0, 1)
            ram_used_gb = round(used / (1024 * 1024), 1)
            ram_total_gb = round(tot / (1024 * 1024), 1)
    except Exception:
        pass
    try:
        du = shutil.disk_usage(Path.home())
        disk_pct = round((du.used / du.total) * 100.0, 1) if du.total else 0.0
    except Exception:
        pass
    try:
        from ui_v6 import rust_core_bin as _rcb
        rt = _rcb.run_rust_json(["thermal"], timeout=1.0)
        if rt and isinstance(rt.get("package_c"), (int, float)) and rt["package_c"] > 5:
            temp_c = round(float(rt["package_c"]), 1)
        if rt and isinstance(rt.get("battery_pct"), int):
            bat_pct = rt["battery_pct"]
    except Exception:
        pass
    if temp_c is None:
        for tz in sorted(Path("/sys/class/thermal").glob("thermal_zone*/temp")):
            try:
                v = int(tz.read_text().strip()) / 1000.0
                if 15.0 <= v <= 115.0:
                    temp_c = round(max(temp_c or v, v), 1)
            except Exception:
                pass
    if bat_pct is None:
        for bp in sorted(Path("/sys/class/power_supply").glob("BAT*/capacity")):
            try:
                bat_pct = int(bp.read_text().strip())
                break
            except Exception:
                pass
    try:
        ollama_on = subprocess.run(["pgrep", "-x", "ollama"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0).returncode == 0
        aitana_on = subprocess.run(["pgrep", "-f", r"start-aitana[.]py|start-jarvis[.]py|jarvis_gui[.]py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0).returncode == 0
    except Exception:
        pass
    return {
        "ok": True,
        "cpu_pct": cpu_pct,
        "ram_pct": ram_pct,
        "ram_used_gb": ram_used_gb,
        "ram_total_gb": ram_total_gb,
        "temp_c": temp_c,
        "disk_pct": disk_pct,
        "bat_pct": bat_pct,
        "ollama_on": ollama_on,
        "aitana_on": aitana_on,
    }


def list_heavy_processes(limit: int = 8) -> list[dict]:
    try:
        from ui_v6 import rust_core_bin as _rcb
        data = _rcb.run_rust_json(
            ["procs", "--limit", str(max(1, int(limit))), "--sort", "ram", "--user-only", "--exclude-protected"],
            timeout=1.5,
        )
        procs = (data or {}).get("processes")
        if isinstance(procs, list):
            return [
                {
                    "pid": int(p["pid"]),
                    "cpu": float(p.get("cpu", 0.0)),
                    "ram_mb": float(p.get("ram_mb", 0.0)),
                    "name": str(p.get("name", ""))[:32],
                }
                for p in procs[:limit]
            ]
    except Exception:
        pass
    try:
        out = subprocess.check_output(
            ["ps", "-u", str(os.getuid()), "-o", "pid=,pcpu=,rss=,comm=", "--sort=-rss"],
            text=True, stderr=subprocess.DEVNULL, timeout=2.0,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    rows: list[dict] = []
    for ln in out.splitlines():
        parts = ln.strip().split(None, 3)
        if len(parts) < 4:
            continue
        pid, cpu, rss_kb, comm = int(parts[0]), float(parts[1]), int(parts[2]), parts[3].strip()
        if pid == os.getpid() or comm.lower() in _PROTECTED_PROCS:
            continue
        rows.append({"pid": pid, "cpu": round(cpu, 1), "ram_mb": round(rss_kb / 1024.0, 1), "name": comm[:32]})
        if len(rows) >= limit:
            break
    return rows


def terminate_user_process(pid: int) -> tuple[bool, str]:
    try:
        target = int(pid)
        if target <= 1 or target == os.getpid():
            return False, "PID protegido."
        comm = Path(f"/proc/{target}/comm").read_text(encoding="utf-8", errors="ignore").strip()
        if comm.lower() in _PROTECTED_PROCS:
            return False, f"Proceso del sistema protegido: {comm}"
        os.kill(target, 15)
        return True, f"Se envió cierre limpio a {comm} (PID {target})."
    except ProcessLookupError:
        return False, "El proceso ya estaba cerrado."
    except PermissionError:
        return False, "Sin permisos para cerrar ese proceso."
    except Exception as exc:
        return False, str(exc)


def execute_deck_action(action: str, arg: str = "") -> dict:
    """Execute a whitelisted LeoraDeck Stream Deck action."""
    act = str(action or "").strip().lower()
    env = os.environ.copy()
    env.setdefault("DISPLAY", ":0")

    if act in ("play_pause", "next", "previous"):
        return send_media_command(act)

    if act in ("vol_up", "vol_down", "vol_mute"):
        return adjust_volume(act)

    if act == "set_volume":
        pct = max(0, min(100, int(float(arg or 50))))
        if shutil.which("pactl"):
            subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{pct}%"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
            return {"ok": True, "volume": pct, "msg": f"Volumen al {pct}%"}
        return {"ok": False, "msg": "pactl no disponible."}

    if act == "mic_mute":
        if shutil.which("pactl"):
            subprocess.run(["pactl", "set-source-mute", "@DEFAULT_SOURCE@", "toggle"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
            return {"ok": True, "msg": "🎙 Micrófono alternado (silencio/activo)"}
        return {"ok": False, "msg": "pactl no disponible."}

    if act == "screenshot":
        out_dir = Path.home() / "Imágenes/Capturas"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"LeoDeck_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        if shutil.which("spectacle"):
            subprocess.Popen(["spectacle", "-b", "-n", "-o", str(out)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return {"ok": True, "msg": f"📸 Captura guardada: {out.name}"}
        return {"ok": False, "msg": "spectacle no disponible."}

    if act == "toggle_theme":
        app_py = Path.home() / ".local/share/leoos/appearance.py"
        if app_py.is_file():
            subprocess.Popen(["/usr/bin/python3", str(app_py), "toggle"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return {"ok": True, "msg": "🌗 Alternando tema Día / Noche…"}
        return {"ok": False, "msg": "appearance.py no encontrado."}

    if act == "open_aitana":
        aitana_bin = Path.home() / ".local/bin/aitana"
        if aitana_bin.is_file():
            subprocess.Popen([str(aitana_bin)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return {"ok": True, "msg": "✨ Abriendo Aitana…"}
        return {"ok": False, "msg": "Aitana no encontrada."}

    if act == "timer_start":
        from ui_v6 import live_activities
        sec = max(10, min(7200, int(arg or 300)))
        mins = max(1, sec // 60)
        live_activities.upsert_activity("leodeck_timer", f"Temporizador {mins} min", icon="🍅" if mins == 25 else "⏱", duration_sec=sec, accent="#30D158")
        return {"ok": True, "msg": f"⏱ Temporizador de {mins} min activo en la barra superior"}

    if act == "timer_stop":
        from ui_v6 import live_activities
        live_activities.stop_activity("leodeck_timer")
        return {"ok": True, "msg": "⏹ Temporizador detenido"}

    if act == "launch_app" and arg in _SAFE_APPS:
        lbl, cmd = _SAFE_APPS[arg]
        if Path(cmd[0]).is_file():
            subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return {"ok": True, "msg": f"Abriendo {lbl}…"}
        return {"ok": False, "msg": f"{lbl} no encontrado."}

    if act == "kill_pid":
        ok, msg = terminate_user_process(int(arg or 0))
        return {"ok": ok, "msg": msg}

    if act == "procs":
        return {"ok": True, "procs": list_heavy_processes(limit=8)}

    if act == "sys_stats":
        return get_system_stats()

    if act == "doctor_fix":
        from ui_v6 import leo_doctor
        return leo_doctor.run_fix("all_safe")

    if act == "open_interpreter":
        subprocess.Popen(["python3", "-m", "ui_v6.live_interpreter"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return {"ok": True, "msg": "🌐 Abriendo Intérprete en Vivo de Aitana…"}

    if act == "approvals":
        from ui_v6 import leodeck_approvals
        return {"ok": True, "approvals": leodeck_approvals.list_pending_approvals()}

    if act == "approve":
        from ui_v6 import leodeck_approvals
        parts = str(arg or "").split(":", 1)
        rid = parts[0].strip()
        allow = len(parts) > 1 and parts[1].strip() in ("1", "true", "yes", "allow")
        return leodeck_approvals.resolve_any_approval(rid, allow)

    if act == "now_playing":
        vol = _current_volume_pct()
        mpris = get_mpris_now_playing()
        if mpris:
            return {"ok": True, "track": mpris, "volume": vol}
        np_file = Path.home() / ".cache/leoos/musica_now_playing.json"
        if np_file.is_file():
            try:
                return {"ok": True, "track": json.loads(np_file.read_text(encoding="utf-8")), "volume": vol}
            except Exception:
                pass
        return {"ok": True, "track": {"title": "Música Leo en pausa", "artist": "LeoraOS"}, "volume": vol}

    return {"ok": False, "msg": f"Acción no reconocida: {act}"}


_TOKEN_FILE = Path.home() / ".config/leoos/leodeck_token"


def _load_or_create_token() -> str:
    """Persist a stable per-machine LAN token (0600) so phone bookmarks & QR codes never break on restart."""
    if _TOKEN_FILE.is_file():
        tok = _TOKEN_FILE.read_text(encoding="utf-8", errors="ignore").strip()
        if len(tok) >= 10:
            return tok
    tok = secrets.token_urlsafe(12)
    try:
        _TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        _TOKEN_FILE.write_text(tok + "\n", encoding="utf-8")
        _TOKEN_FILE.chmod(0o600)
    except OSError:
        pass
    return tok


class LeoDeckServer:
    """Lightweight LAN/USB HTTP server turning any old mobile browser into a LeoraOS Touch Stream Deck."""

    def __init__(self):
        self._srv = None
        self.port = 0
        self.token = _load_or_create_token()
        self.usb_status: dict = {}

    def start(self, port: int = 0, *, auto_usb: bool = True) -> str:
        if self._srv is None:
            parent = self

            class _Handler(http.server.BaseHTTPRequestHandler):
                def log_message(self, _fmt, *_args):
                    pass

                def do_GET(self):
                    parsed = urllib.parse.urlparse(self.path)
                    qs = urllib.parse.parse_qs(parsed.query)
                    if parsed.path == "/ping":
                        client_ip = str(self.client_address[0] if self.client_address else "")
                        is_lan = client_ip.startswith(("127.", "192.168.", "10.", "172.16.", "172.17.", "172.18.", "172.19.", "172.2", "172.30.", "172.31."))
                        ping_obj = {"ok": True, "app": "LeoraDeck", "port": parent.port, "ip": get_lan_ip()}
                        if is_lan:
                            ping_obj["token"] = parent.token
                        raw_ping = json.dumps(ping_obj).encode("utf-8")
                        self.send_response(200)
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.send_header("Content-Length", str(len(raw_ping)))
                        self.end_headers()
                        self.wfile.write(raw_ping)
                        return
                    if parsed.path == "/LeoraDeck-Android.apk":
                        apk = next(
                            (p for p in (
                                Path.home() / "leoos-build/apks/LeoraDeck-Android.apk",
                                Path.home() / "LeoraOS-Web/site/downloads/LeoraDeck-Android.apk",
                                Path("/opt/leoos/share/leoos/LeoraDeck-Android.apk"),
                            ) if p.is_file()),
                            None,
                        )
                        if apk:
                            data = apk.read_bytes()
                            self.send_response(200)
                            self.send_header("Content-Type", "application/vnd.android.package-archive")
                            self.send_header("Content-Disposition", 'attachment; filename="LeoraDeck-Android.apk"')
                            self.send_header("Content-Length", str(len(data)))
                            self.end_headers()
                            self.wfile.write(data)
                            return
                        self.send_response(404)
                        self.end_headers()
                        return
                    tok = (qs.get("token") or [""])[0]
                    if tok != parent.token:
                        self.send_response(403)
                        self.send_header("Content-Type", "text/plain; charset=utf-8")
                        self.end_headers()
                        self.wfile.write("Token desactualizado. Cierra y vuelve a abrir Ajustes → Móvil y LeoraDeck y escanea el QR actualizado.".encode("utf-8"))
                        return
                    if parsed.path == "/icon":
                        raw = _resolve_icon_svg((qs.get("name") or [""])[0])
                        if raw:
                            self.send_response(200)
                            self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
                            self.send_header("Cache-Control", "public, max-age=3600")
                            self.send_header("Content-Length", str(len(raw)))
                            self.end_headers()
                            self.wfile.write(raw)
                            return
                        self.send_response(404)
                        self.end_headers()
                        return
                    if parsed.path == "/art":
                        art = Path.home() / ".cache/leoos/musica_art.png"
                        if art.is_file():
                            raw = art.read_bytes()
                            self.send_response(200)
                            self.send_header("Content-Type", "image/png")
                            self.send_header("Content-Length", str(len(raw)))
                            self.end_headers()
                            self.wfile.write(raw)
                            return
                        self.send_response(404)
                        self.end_headers()
                        return
                    if parsed.path == "/api":
                        a = (qs.get("a") or [""])[0]
                        arg = (qs.get("arg") or [""])[0]
                        payload = json.dumps(execute_deck_action(a, arg), ensure_ascii=False).encode("utf-8")
                        self.send_response(200)
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.send_header("Cache-Control", "no-store")
                        self.send_header("Content-Length", str(len(payload)))
                        self.end_headers()
                        self.wfile.write(payload)
                        return
                    body = render_leodeck_html(parent.token, _SAFE_APPS)
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

            self._srv = http.server.ThreadingHTTPServer(("0.0.0.0", int(port)), _Handler)
            self._srv.daemon_threads = True
            self.port = self._srv.server_address[1]
            threading.Thread(target=self._srv.serve_forever, daemon=True).start()
            if auto_usb:
                self.usb_status = attach_usb_deck(self.port, self.token, open_browser=True)
        return f"http://{get_lan_ip()}:{self.port}/?token={self.token}"

    def stop(self) -> None:
        if self._srv is not None:
            try:
                self._srv.shutdown()
                self._srv.server_close()
            except Exception:
                pass
            self._srv = None
            self.port = 0
