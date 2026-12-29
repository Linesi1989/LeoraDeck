#!/usr/bin/env python3
"""Native media control (MPRIS D-Bus + playerctl + xdotool) and USB ADB Deck bridge for LeoDeck."""
from __future__ import annotations

import os
import shutil
import subprocess
from typing import Any

from ui_v6.leotv_remote import (
    query_leotv_status,
    send_leotv_command,
    send_leotv_window_key,
)

_MPRIS_METHOD = {
    "play_pause": "PlayPause",
    "next": "Next",
    "previous": "Previous",
}

_XDO_KEY = {
    "play_pause": "XF86AudioPlay",
    "next": "XF86AudioNext",
    "previous": "XF86AudioPrev",
}


def _mpris_bus_names() -> list[str]:
    """List active org.mpris.MediaPlayer2.* D-Bus services."""
    try:
        import dbus  # type: ignore
        bus = dbus.SessionBus()
        names = [str(n) for n in bus.list_names() if str(n).startswith("org.mpris.MediaPlayer2.")]
        # Prefer LeoraMusic if active, then any other player
        names.sort(key=lambda n: (0 if "leo" in n.lower() or "musica" in n.lower() else 1, n))
        return names
    except Exception:
        return []


def _any_mpris_playing() -> bool:
    """Return True if any MPRIS2 player (e.g. Música Leo or browser) is currently Playing."""
    try:
        import dbus  # type: ignore
        bus = dbus.SessionBus()
        for svc in _mpris_bus_names():
            try:
                proxy = bus.get_object(svc, "/org/mpris/MediaPlayer2")
                props = dbus.Interface(proxy, "org.freedesktop.DBus.Properties")
                if str(props.Get("org.mpris.MediaPlayer2.Player", "PlaybackStatus")) == "Playing":
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def send_media_command(action: str) -> dict[str, Any]:
    """Trigger Play/Pause, Next, or Previous via LeoraTV IPC, playerctl, MPRIS D-Bus, or XF86 keys."""
    act = str(action or "").strip().lower()
    if act not in _MPRIS_METHOD:
        return {"ok": False, "msg": f"Acción multimedia no soportada: {act}"}

    # 1. Native LeoraTV remote socket (prioritize when LeoraTV is playing, or active & no MPRIS player is playing)
    tv_st = query_leotv_status()
    if tv_st and (tv_st.get("playing") or (tv_st.get("active") and not _any_mpris_playing())):
        res = send_leotv_command(act)
        if res and res.get("ok"):
            return res

    # 2. Fallback for an already-open LeoraTV window launched before the socket bridge existed
    if tv_st is None and not _any_mpris_playing():
        xdo_tv = send_leotv_window_key(act)
        if xdo_tv and xdo_tv.get("ok"):
            return xdo_tv

    if shutil.which("playerctl"):
        cmd_map = {"play_pause": "play-pause", "next": "next", "previous": "previous"}
        res = subprocess.run(
            ["playerctl", cmd_map[act]],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2,
        )
        if res.returncode == 0:
            return {"ok": True, "backend": "playerctl", "msg": f"Multimedia: {act}"}

    try:
        import dbus  # type: ignore
        bus = dbus.SessionBus()
        players = _mpris_bus_names()
        for svc in players:
            try:
                proxy = bus.get_object(svc, "/org/mpris/MediaPlayer2")
                iface = dbus.Interface(proxy, "org.mpris.MediaPlayer2.Player")
                getattr(iface, _MPRIS_METHOD[act])()
                short = svc.split("org.mpris.MediaPlayer2.", 1)[-1]
                return {"ok": True, "backend": "mpris", "player": short, "msg": f"Multimedia ({short}): {act}"}
            except Exception:
                continue
    except Exception:
        pass

    if shutil.which("xdotool"):
        env = os.environ.copy()
        env.setdefault("DISPLAY", ":0")
        res = subprocess.run(
            ["xdotool", "key", "--clearmodifiers", _XDO_KEY[act]],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2,
        )
        if res.returncode == 0:
            return {"ok": True, "backend": "xdotool", "msg": f"Tecla multimedia enviada: {act}"}

    return {"ok": False, "msg": "No hay reproductor MPRIS activo ni playerctl/xdotool."}


def get_mpris_now_playing() -> dict[str, str] | None:
    """Read active track/video title from LeoraTV IPC or MPRIS D-Bus if any player is running."""
    tv_st = query_leotv_status()
    if tv_st and tv_st.get("active") and (tv_st.get("playing") or not _any_mpris_playing()):
        return {
            "title": str(tv_st.get("title") or "LeoraTV"),
            "artist": "LeoraTV",
            "status": "Playing" if tv_st.get("playing") else "Paused",
        }
    try:
        import dbus  # type: ignore
        bus = dbus.SessionBus()
        for svc in _mpris_bus_names():
            try:
                proxy = bus.get_object(svc, "/org/mpris/MediaPlayer2")
                props = dbus.Interface(proxy, "org.freedesktop.DBus.Properties")
                meta = props.Get("org.mpris.MediaPlayer2.Player", "Metadata")
                status = str(props.Get("org.mpris.MediaPlayer2.Player", "PlaybackStatus"))
                title = str(meta.get("xesam:title") or "").strip()
                artists = meta.get("xesam:artist") or []
                artist = ", ".join(str(a) for a in artists if str(a).strip())
                if title:
                    return {"title": title, "artist": artist or "LeoraOS", "status": status}
            except Exception:
                continue
    except Exception:
        pass
    return None


def adjust_volume(action: str) -> dict[str, Any]:
    """Adjust system audio volume or mute via PulseAudio/PipeWire pactl."""
    act = str(action or "").strip().lower()
    if act not in ("vol_up", "vol_down", "vol_mute"):
        return {"ok": False, "msg": f"Acción de volumen inválida: {act}"}
    if not shutil.which("pactl"):
        return {"ok": False, "msg": "pactl no disponible."}
    val = {"vol_up": "+5%", "vol_down": "-5%", "vol_mute": "toggle"}[act]
    sub = "set-sink-mute" if act == "vol_mute" else "set-sink-volume"
    res = subprocess.run(
        ["pactl", sub, "@DEFAULT_SINK@", val],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2,
    )
    if res.returncode == 0:
        return {"ok": True, "msg": f"Volumen actualizado ({act})"}
    return {"ok": False, "msg": "No se pudo ajustar el volumen."}


def attach_usb_deck(port: int, token: str, *, serial: str = "", open_browser: bool = True) -> dict[str, Any]:
    """Bind LeoraDeck over USB via `adb reverse` and optionally open it on the connected Android phone."""
    adb = shutil.which("adb")
    if not adb:
        return {"ok": False, "mode": "usb", "msg": "ADB no está instalado."}
    try:
        out = subprocess.check_output([adb, "devices"], text=True, stderr=subprocess.DEVNULL, timeout=3)
    except (OSError, subprocess.SubprocessError) as exc:
        return {"ok": False, "mode": "usb", "msg": f"Error ejecutando ADB: {exc}"}

    ready = [
        ln.split()[0]
        for ln in out.splitlines()[1:]
        if len(ln.split()) >= 2 and ln.split()[1] == "device"
    ]
    if not ready:
        return {
            "ok": False,
            "mode": "usb",
            "msg": "Móvil no autorizado en ADB (activa Depuración USB o usa el QR por Wi-Fi).",
        }
    target = serial if serial in ready else ready[0]
    base = [adb, "-s", target]
    rev = subprocess.run(
        base + ["reverse", f"tcp:{int(port)}", f"tcp:{int(port)}"],
        capture_output=True, text=True, timeout=4,
    )
    if rev.returncode != 0:
        return {"ok": False, "mode": "usb", "serial": target, "msg": (rev.stderr or rev.stdout).strip()[:160]}

    usb_url = f"http://127.0.0.1:{int(port)}/?token={token}"
    opened = False
    if open_browser:
        op = subprocess.run(
            base + ["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", usb_url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4,
        )
        opened = op.returncode == 0
    return {
        "ok": True,
        "mode": "usb",
        "serial": target,
        "usb_url": usb_url,
        "opened_on_phone": opened,
        "msg": f"LeoraDeck conectado por USB en {target}" + (" y abierto en el móvil." if opened else "."),
    }
