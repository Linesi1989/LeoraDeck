#!/usr/bin/env python3
"""LeoraDeck Pro — Liquid Glass 4-Way Navigation + PhoneBox Desktop Companion & Stream Deck Keycap UI.

Modular architecture (styles in leodeck_styles.py, ES5 logic in leodeck_script.py).
100% ES5 + Flexbox (runs smoothly on ANY old Android 5+ or iOS 10+ browser, zero CDN, zero scroll).
"""
from __future__ import annotations

import urllib.parse

from ui_v6.leodeck_script import render_leodeck_js
from ui_v6.leodeck_styles import LEODECK_CSS

_GLYPHS: dict[str, str] = {
    "prev": '<svg class="kc-gly" viewBox="0 0 24 24" fill="currentColor"><rect x="4" y="5" width="2.6" height="14" rx="1.3"/><path d="M19 6.2a1.2 1.2 0 0 0-1.9-.98l-9.2 6.0a1.2 1.2 0 0 0 0 2.0l9.2 6.0A1.2 1.2 0 0 0 19 18.2V6.2z"/></svg>',
    "play": '<svg class="kc-gly" viewBox="0 0 24 24" fill="currentColor"><path d="M5 5.8a1.2 1.2 0 0 1 1.85-1.0l7.4 4.8a1.2 1.2 0 0 1 0 2.0l-7.4 4.8A1.2 1.2 0 0 1 5 15.4V5.8z" transform="translate(0 1.4)"/><rect x="16.5" y="5.5" width="2.8" height="13" rx="1.2"/></svg>',
    "next": '<svg class="kc-gly" viewBox="0 0 24 24" fill="currentColor"><rect x="17.4" y="5" width="2.6" height="14" rx="1.3"/><path d="M5 6.2a1.2 1.2 0 0 1 1.9-.98l9.2 6.0a1.2 1.2 0 0 1 0 2.0l-9.2 6.0A1.2 1.2 0 0 1 5 18.2V6.2z"/></svg>',
    "vol_down": '<svg class="kc-gly" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5L6 9H3v6h3l5 4V5z" fill="currentColor" stroke="none"/><path d="M15.5 9.5a4 4 0 0 1 0 5"/></svg>',
    "vol_mute": '<svg class="kc-gly" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5L6 9H3v6h3l5 4V5z" fill="currentColor" stroke="none"/><line x1="16" y1="9" x2="21" y2="15"/><line x1="21" y1="9" x2="16" y2="15"/></svg>',
    "vol_up": '<svg class="kc-gly" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5L6 9H3v6h3l5 4V5z" fill="currentColor" stroke="none"/><path d="M15.5 9.5a4 4 0 0 1 0 5"/><path d="M18.6 6.8a8 8 0 0 1 0 10.4"/></svg>',
    "stop": '<svg class="kc-gly" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="2.6"/></svg>',
}


def _keycap(
    action: str,
    icon: str,
    label: str,
    glow: str,
    *,
    arg: str = "",
    key_id: str = "",
    badge: str = "",
    wide: bool = False,
    token: str = "",
    icon_slug: str = "",
    glyph: str = "",
) -> str:
    id_attr = f' id="{key_id}"' if key_id else ""
    cls = "kc wide" if wide else "kc"
    bdg = f'<span class="kc-bdg" id="{key_id}-b">{badge}</span>' if badge or key_id else ""
    if icon_slug and token:
        src = f"/icon?token={urllib.parse.quote(token)}&name={urllib.parse.quote(icon_slug)}"
        visual = (
            f'<img class="kc-svg" src="{src}" alt="" '
            f'onerror="this.style.display=\'none\';if(this.nextSibling)this.nextSibling.style.display=\'inline\'">'
            f'<span class="kc-ico" style="display:none;text-shadow:0 0 14px {glow}">{icon}</span>'
        )
    elif glyph and glyph in _GLYPHS:
        visual = f'<span class="kc-pill" style="background:{glow}2a;border-color:{glow}72;color:#f8fafc">{_GLYPHS[glyph]}</span>'
    else:
        visual = f'<span class="kc-ico" style="text-shadow:0 0 14px {glow}">{icon}</span>'
    return (
        f'<button type="button" class="{cls}"{id_attr} '
        f'data-act="{action}" data-arg="{arg}" data-glow="{glow}" '
        f'style="border-color:{glow}66;box-shadow:0 8px 20px {glow}22,inset 0 1px 0 rgba(255,255,255,.26)">'
        f'{bdg}'
        f'{visual}'
        f'<span class="kc-lbl">{label}</span>'
        f'<span class="kc-led" style="background:{glow};box-shadow:0 0 10px {glow}"></span>'
        f'</button>'
    )


def _ring_gauge(arc_id: str, txt_id: str, label: str, color: str) -> str:
    return (
        f'<div class="g-box">'
        f'<svg class="g-svg" viewBox="0 0 64 64">'
        f'<circle class="g-bg" cx="32" cy="32" r="26"/>'
        f'<circle id="{arc_id}" class="g-arc" cx="32" cy="32" r="26" '
        f'style="stroke:{color};stroke-dasharray:163.36;stroke-dashoffset:163.36" '
        f'transform="rotate(-90 32 32)"/>'
        f'<text id="{txt_id}" class="g-val" x="32" y="36" text-anchor="middle">--</text>'
        f'</svg><div class="g-lbl">{label}</div></div>'
    )


def render_leodeck_html(token: str, apps: dict[str, tuple[str, list[str]]]) -> bytes:
    """Render Liquid Glass Stream Deck + PhoneBox Desktop Monitor HTML."""
    qtok = urllib.parse.quote(token)
    deck_keys = "".join([
        _keycap("previous", "⏮", "Anterior", "#38BDF8", glyph="prev"),
        _keycap("play_pause", "⏯", "Play / Pausa", "#0A84FF", key_id="k-play", glyph="play"),
        _keycap("next", "⏭", "Siguiente", "#38BDF8", glyph="next"),
        _keycap("vol_down", "🔉", "Vol -5%", "#60A5FA", glyph="vol_down"),
        _keycap("vol_mute", "🔊", "Silenciar", "#0A84FF", key_id="k-vol", badge="50%", glyph="vol_mute"),
        _keycap("vol_up", "🔊", "Vol +5%", "#34D399", glyph="vol_up"),
        _keycap("open_aitana", "✨", "Aitana IA", "#BF5AF2", token=token, icon_slug="aitana"),
        _keycap("screenshot", "📸", "Captura", "#38BDF8", token=token, icon_slug="screenshot"),
        _keycap("toggle_theme", "🌗", "Día / Noche", "#FF9F0A", token=token, icon_slug="theme"),
        _keycap("mic_mute", "🎙", "Micrófono", "#FF453A", token=token, icon_slug="mic"),
        _keycap("timer_start", "⏱", "Pomodoro 25m", "#30D158", arg="1500", key_id="k-tmr", token=token, icon_slug="timer"),
        _keycap("launch_app", "🎵", "Leora Música", "#FA233B", arg="musica", token=token, icon_slug="musica"),
    ])

    app_cols = ["#FA233B", "#0A84FF", "#FF453A", "#FFD60A", "#30D158", "#BF5AF2", "#FF9F0A", "#64D2FF", "#5E5CE6", "#34D399"]
    app_keys_list = []
    for idx, (k, (lbl, _cmd)) in enumerate(apps.items()):
        parts = lbl.split(" ", 1)
        ico = parts[0] if len(parts) > 1 else "⚡"
        name = parts[1] if len(parts) > 1 else lbl
        app_keys_list.append(_keycap("launch_app", ico, name, app_cols[idx % len(app_cols)], arg=k, token=token, icon_slug=k))
    app_keys_list.append(_keycap("timer_start", "⏱", "Timer 5m", "#38BDF8", arg="300", token=token, icon_slug="timer"))
    app_keys_list.append(_keycap("timer_stop", "⏹", "Parar Timer", "#FF453A", glyph="stop"))
    apps_keys = "".join(app_keys_list)

    gauges_html = "".join([
        _ring_gauge("g-cpu", "gt-cpu", "CPU", "#38BDF8"),
        _ring_gauge("g-ram", "gt-ram", "RAM", "#34D399"),
        _ring_gauge("g-tmp", "gt-tmp", "Temp", "#fde047"),
        _ring_gauge("g-bat", "gt-bat", "Energía", "#BF5AF2"),
    ])

    js = render_leodeck_js(token)
    html = f"""<!doctype html>
<html lang="es"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#05070e">
<title>Leora Deck · Liquid Glass Pro</title>
<style>{LEODECK_CSS}</style>
</head><body class="th-sapphire">
<div class="shell">
  <div class="main-col">
  <div class="topbar">
    <div class="brand"><img class="brand-ico" src="/icon?token={qtok}&name=logo" alt=""><span class="led"></span>Leora Deck <span style="color:#fde047;margin-left:5px;font-weight:700">PRO</span><span id="apprBadge" class="appr-badge">0</span></div>
    <div style="display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;">
      <span id="miniStat" class="stats-mini">CPU --% · RAM --%</span>
      <a class="tb-btn" href="/LeoraDeck-Android.apk" style="text-decoration:none">APK</a>
      <button type="button" class="tb-btn" id="btnFs">⛶</button>
    </div>
  </div>

  <div class="np-strip">
    <div id="npBlur" class="np-blur"></div>
    <img id="npArt" class="np-art" src="/art?token={qtok}" onerror="this.style.opacity=0.2" alt="">
    <div class="np-txt">
      <div id="npTitle" class="np-t">Leora Música</div>
      <div id="toast" class="np-s">Conectado · Liquid Glass Deck</div>
    </div>
    <div id="eqBars" class="eq-bars paused"><i></i><i></i><i></i></div>
    <span id="hdrClock" class="hdr-clk">--:--</span>
  </div>

  <div class="stage">
    <div id="p-deck" class="page on">
      <div class="deck-grid">{deck_keys}</div>
    </div>

    <div id="p-apps" class="page">
      <div class="deck-grid">{apps_keys}</div>
    </div>

    <div id="p-clock" class="page">
      <div class="scroll-box">
        <div class="card">
          <div id="bigClock" class="big-clock">--:--</div>
          <div id="bigDate" class="big-date">LeoraOS 1 Flowers Gate</div>
          <div style="display:-webkit-flex;display:flex;-webkit-flex-wrap:wrap;flex-wrap:wrap;height:185px">
            {_keycap("timer_start", "⏱", "5 min", "#38BDF8", arg="300", token=token, icon_slug="timer")}
            {_keycap("timer_start", "⏱", "15 min", "#0A84FF", arg="900", token=token, icon_slug="timer")}
            {_keycap("timer_start", "🍅", "25 min", "#30D158", arg="1500", token=token, icon_slug="timer")}
            {_keycap("timer_start", "🔥", "45 min", "#FF9F0A", arg="2700", token=token, icon_slug="timer")}
            {_keycap("timer_stop", "⏹", "Detener", "#FF453A", glyph="stop")}
            {_keycap("toggle_theme", "🌗", "Día/Noche", "#BF5AF2", token=token, icon_slug="theme")}
          </div>
        </div>
        <div class="card">
          <div style="font-size:11px;font-weight:800;color:#fde047;text-transform:uppercase;letter-spacing:.6px;margin-bottom:6px">Estilo Liquid Glass Dock</div>
          <div class="chip-row">
            <button type="button" id="dm-lens" class="chip on" data-dockmode="lens">01 Glass Lens</button>
            <button type="button" id="dm-hop" class="chip" data-dockmode="hop">02 Hop</button>
            <button type="button" id="dm-notch" class="chip" data-dockmode="notch">03 Liquid Notch</button>
            <button type="button" id="dm-pill" class="chip" data-dockmode="pill">04 Name Pill</button>
          </div>
          <div style="font-size:11px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:.6px;margin:6px 0">Tema del Panel</div>
          <div class="chip-row">
            <button type="button" id="th-sapphire" class="chip on" data-theme="sapphire">Zafiro</button>
            <button type="button" id="th-obsidian" class="chip" data-theme="obsidian">Obsidiana Oro</button>
            <button type="button" id="th-emerald" class="chip" data-theme="emerald">Esmeralda</button>
            <button type="button" id="th-amber" class="chip" data-theme="amber">Ámbar</button>
          </div>
        </div>
      </div>
    </div>

    <div id="p-sys" class="page">
      <div class="scroll-box">
        <div class="card">
          <div class="gauge-grid">{gauges_html}</div>
          <div class="vol-wrap">
            <span id="volLbl">🔊 50%</span>
            <input id="volSlider" class="vol-rng" type="range" min="0" max="100" value="50">
          </div>
          <div class="meter-row"><span>Sistema</span><span id="envTxt">--</span></div>
          <div class="meter-row"><span>IA Local</span><span id="aiTxt">Aitana: -- · Ollama: --</span></div>
          <div style="display:-webkit-flex;display:flex;margin-top:10px">
            <button type="button" class="tb-btn" style="-webkit-flex:1;flex:1;margin-left:0;padding:9px;background:rgba(16,185,129,.22);border-color:#34D399" data-act="doctor_fix">🩺 LeoraDoctor 1-Clic</button>
            <button type="button" class="tb-btn" style="-webkit-flex:1;flex:1;padding:9px;background:rgba(191,90,242,.22);border-color:#BF5AF2" data-act="open_interpreter">🌐 Intérprete IA</button>
          </div>
        </div>
        <div class="card">
          <div style="display:-webkit-flex;display:flex;-webkit-justify-content:space-between;justify-content:space-between;-webkit-align-items:center;align-items:center;margin-bottom:6px">
            <span style="font-size:11px;font-weight:800;color:#94a3b8;text-transform:uppercase">Apps pesadas (1 toque para cerrar)</span>
            <button type="button" class="tb-btn" id="btnRefProcs">↻</button>
          </div>
          <div id="procs">Cargando…</div>
        </div>
      </div>
    </div>
  </div>
  </div>

  <div id="apprOv" class="appr-ov">
    <div class="appr-box">
      <div id="apprSrc" class="appr-src">🛡 APROBACIÓN REQUERIDA</div>
      <div id="apprTitle" class="appr-title">¿Permitir esta acción?</div>
      <div id="apprDet" class="appr-det"></div>
      <div class="appr-btns">
        <button type="button" class="appr-btn appr-no" id="btnApprNo">✕ Rechazar</button>
        <button type="button" class="appr-btn appr-yes" id="btnApprYes">✓ Permitir</button>
      </div>
    </div>
  </div>

  <div class="dock-wrap">
    <div id="dockBar" class="dock mode-lens">
      <div id="dockLens" class="dock-lens"></div>
      <button type="button" id="n-deck" class="on" data-tab="deck"><img class="dock-ico" src="/icon?token={qtok}&name=deck" alt=""><span class="dock-lbl">Deck</span></button>
      <button type="button" id="n-apps" data-tab="apps"><img class="dock-ico" src="/icon?token={qtok}&name=apps" alt=""><span class="dock-lbl">Apps</span></button>
      <button type="button" id="n-clock" data-tab="clock"><img class="dock-ico" src="/icon?token={qtok}&name=timer" alt=""><span class="dock-lbl">Reloj</span></button>
      <button type="button" id="n-sys" data-tab="sys"><img class="dock-ico" src="/icon?token={qtok}&name=monitor" alt=""><span class="dock-lbl">Monitor</span></button>
    </div>
  </div>
</div>
<script>{js}</script></body></html>"""
    return html.encode("utf-8")
