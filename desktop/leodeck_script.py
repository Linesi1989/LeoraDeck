#!/usr/bin/env python3
"""LeoraDeck Pro — ES5 Client Script (Liquid Glass 4-Way Dock, PhoneBox Live Gauges & Touch Stream Deck)."""
from __future__ import annotations

import json


def render_leodeck_js(token: str) -> str:
    """Return 100% ES5-compatible JavaScript driving LeoraDeck UI, gauges, themes, and Liquid Glass dock."""
    return f"""
var TK = {json.dumps(token)};
var ACTIVE_TAB = "deck";
var RING_CIRC = 163.36;
var CUR_APPR_ID = "";
var LAST_VIB_ID = "";

function setTxt(id, val) {{
  var el = document.getElementById(id);
  if (el) el.textContent = val;
}}

function apiGet(qs, cb) {{
  var xhr = new XMLHttpRequest();
  xhr.open("GET", "/api?token=" + encodeURIComponent(TK) + "&" + qs + "&_=" + new Date().getTime(), true);
  xhr.onreadystatechange = function() {{
    if (xhr.readyState === 4) {{
      if (xhr.status === 200) {{
        try {{ cb(JSON.parse(xhr.responseText)); }} catch (e) {{}}
      }} else {{
        setTxt("toast", "Sesión expirada (" + xhr.status + "): vuelve a escanear el QR");
      }}
    }}
  }};
  xhr.send();
}}

function moveDockLens() {{
  var dock = document.getElementById("dockBar");
  var lens = document.getElementById("dockLens");
  var active = document.getElementById("n-" + ACTIVE_TAB);
  if (!dock || !lens || !active) return;
  lens.style.left = active.offsetLeft + "px";
  lens.style.width = active.offsetWidth + "px";
}}

function setDockMode(mode) {{
  var valid = (mode === "hop" || mode === "notch" || mode === "pill") ? mode : "lens";
  var dock = document.getElementById("dockBar");
  if (dock) dock.className = "dock mode-" + valid;
  var modes = ["lens", "hop", "notch", "pill"];
  for (var i = 0; i < modes.length; i++) {{
    var b = document.getElementById("dm-" + modes[i]);
    if (b) b.className = (modes[i] === valid) ? "chip on" : "chip";
  }}
  try {{ localStorage.setItem("leodeck_dock_mode", valid); }} catch (e) {{}}
  setTimeout(moveDockLens, 40);
}}

function setTheme(th) {{
  var valid = (th === "obsidian" || th === "emerald" || th === "amber") ? th : "sapphire";
  document.body.className = "th-" + valid;
  var list = ["sapphire", "obsidian", "emerald", "amber"];
  for (var i = 0; i < list.length; i++) {{
    var b = document.getElementById("th-" + list[i]);
    if (b) b.className = (list[i] === valid) ? "chip on" : "chip";
  }}
  try {{ localStorage.setItem("leodeck_theme", valid); }} catch (e) {{}}
}}

function goTab(id) {{
  ACTIVE_TAB = id;
  var ids = ["deck", "apps", "clock", "sys"];
  for (var i = 0; i < ids.length; i++) {{
    var k = ids[i];
    var p = document.getElementById("p-" + k);
    var n = document.getElementById("n-" + k);
    if (p) p.className = (k === id) ? "page on" : "page";
    if (n) n.className = (k === id) ? "on" : "";
  }}
  moveDockLens();
  if (id === "sys") {{ loadStats(); loadProcs(); }}
}}

function setGauge(arcId, txtId, pct, label, col) {{
  var clamped = Math.max(0, Math.min(100, Number(pct) || 0));
  var arc = document.getElementById(arcId);
  if (arc) {{
    arc.style.strokeDashoffset = (RING_CIRC * (1 - clamped / 100)).toFixed(1);
    if (col) arc.style.stroke = col;
  }}
  setTxt(txtId, label);
}}

function deckAct(a, arg, btnEl) {{
  if (arg === undefined || arg === null) arg = "";
  if (btnEl && btnEl.className.indexOf("kc") !== -1) {{
    btnEl.className = btnEl.className + " hit";
    setTimeout(function() {{ btnEl.className = btnEl.className.replace(" hit", ""); }}, 170);
  }}
  apiGet("a=" + encodeURIComponent(a) + "&arg=" + encodeURIComponent(arg), function(d) {{
    setTxt("toast", d.msg || "Listo");
    if (a === "kill_pid") setTimeout(loadProcs, 650);
    if (a === "play_pause" || a === "next" || a === "previous" || a === "vol_up" || a === "vol_down" || a === "vol_mute" || a === "set_volume") {{
      setTimeout(loadTrack, 420);
    }}
  }});
}}

function loadTrack() {{
  apiGet("a=now_playing", function(d) {{
    var t = d.track || {{}};
    setTxt("npTitle", (t.title || "Leora Música") + (t.artist ? " · " + t.artist : ""));
    var eq = document.getElementById("eqBars");
    if (eq) eq.className = (t.status === "Playing") ? "eq-bars" : "eq-bars paused";
    if (d.volume !== undefined) {{
      setTxt("k-vol-b", d.volume + "%");
      setTxt("volLbl", "🔊 " + d.volume + "%");
      var vr = document.getElementById("volSlider");
      if (vr) vr.value = d.volume;
    }}
    var artUrl = "/art?token=" + encodeURIComponent(TK) + "&t=" + Math.floor(new Date().getTime() / 15000);
    var art = document.getElementById("npArt");
    var blur = document.getElementById("npBlur");
    if (art) {{ art.src = artUrl; art.style.opacity = 1; }}
    if (blur) blur.style.backgroundImage = 'url("' + artUrl + '")';
  }});
}}

function loadStats() {{
  apiGet("a=sys_stats", function(d) {{
    if (!d || !d.ok) return;
    var temp = (d.temp_c !== null && d.temp_c !== undefined) ? d.temp_c : 0;
    var tPart = temp ? (" · " + Math.round(temp) + "°C") : "";
    setTxt("miniStat", "CPU " + Math.round(d.cpu_pct) + "% · RAM " + Math.round(d.ram_pct) + "%" + tPart);
    var tCol = temp >= 82 ? "#FF453A" : (temp >= 68 ? "#FF9F0A" : "#34D399");
    var cCol = d.cpu_pct >= 80 ? "#FF453A" : (d.cpu_pct >= 55 ? "#FF9F0A" : "#38BDF8");
    var rCol = d.ram_pct >= 85 ? "#FF453A" : "#34D399";
    setGauge("g-cpu", "gt-cpu", d.cpu_pct, Math.round(d.cpu_pct) + "%", cCol);
    setGauge("g-ram", "gt-ram", d.ram_pct, Math.round(d.ram_pct) + "%", rCol);
    setGauge("g-tmp", "gt-tmp", Math.min(100, (temp / 100) * 100), temp ? (Math.round(temp) + "°C") : "--", tCol);
    var bat = (d.bat_pct !== null && d.bat_pct !== undefined) ? d.bat_pct : 100;
    setGauge("g-bat", "gt-bat", bat, (d.bat_pct !== null && d.bat_pct !== undefined) ? (bat + "%") : "AC", bat <= 20 ? "#FF453A" : "#fde047");
    setTxt("envTxt", "RAM " + d.ram_used_gb + "/" + d.ram_total_gb + " GB · Disco " + (d.disk_pct || 0) + "%");
    setTxt("aiTxt", "Aitana: " + (d.aitana_on ? "🟢 ON" : "⚪ OFF") + " · Ollama: " + (d.ollama_on ? "🟢 ON" : "⚪ OFF"));
  }});
}}

function loadProcs() {{
  apiGet("a=procs", function(d) {{
    var list = (d && d.procs) ? d.procs : [];
    var host = document.getElementById("procs");
    if (!host) return;
    host.innerHTML = "";
    if (!list.length) {{ host.textContent = "Todo ligero."; return; }}
    for (var i = 0; i < list.length; i++) {{
      var p = list[i];
      var row = document.createElement("div");
      row.className = "proc";
      var info = document.createElement("span");
      info.textContent = p.name + " · " + p.ram_mb + " MB · CPU " + p.cpu + "%";
      var kb = document.createElement("button");
      kb.type = "button";
      kb.className = "kill-btn";
      kb.textContent = "✕";
      kb.setAttribute("data-act", "kill_pid");
      kb.setAttribute("data-arg", String(p.pid));
      row.appendChild(info);
      row.appendChild(kb);
      host.appendChild(row);
    }}
  }});
}}

function loadApprovals() {{
  apiGet("a=approvals", function(d) {{
    var list = (d && d.approvals) ? d.approvals : [];
    var bdg = document.getElementById("apprBadge");
    var ov = document.getElementById("apprOv");
    if (bdg) {{
      bdg.textContent = String(list.length);
      bdg.className = list.length ? "appr-badge on" : "appr-badge";
    }}
    if (!list.length) {{
      CUR_APPR_ID = "";
      if (ov) ov.className = "appr-ov";
      return;
    }}
    var top = list[0];
    CUR_APPR_ID = top.id || "";
    var srcLabel = (top.source === "antigravity") ? "⚡ ANTIGRAVITY · DECISIÓN" : "🤖 AITANA · ESCUDO NOCA";
    setTxt("apprSrc", srcLabel);
    setTxt("apprTitle", top.title || "Solicitud de aprobación");
    setTxt("apprDet", top.detail || "Confirma en tu móvil para continuar.");
    if (ov) ov.className = "appr-ov on";
    if (CUR_APPR_ID && CUR_APPR_ID !== LAST_VIB_ID) {{
      LAST_VIB_ID = CUR_APPR_ID;
      try {{ if (navigator.vibrate) navigator.vibrate([120, 60, 120]); }} catch (e) {{}}
    }}
  }});
}}

function sendApproval(allow) {{
  if (!CUR_APPR_ID) return;
  var idToSend = CUR_APPR_ID;
  CUR_APPR_ID = "";
  var ov = document.getElementById("apprOv");
  if (ov) ov.className = "appr-ov";
  apiGet("a=approve&arg=" + encodeURIComponent(idToSend + ":" + (allow ? "1" : "0")), function(d) {{
    setTxt("toast", (d && d.msg) ? d.msg : (allow ? "✓ Aprobado" : "✕ Rechazado"));
    setTimeout(loadApprovals, 350);
  }});
}}

function tickClock() {{
  var now = new Date();
  var h = ("0" + now.getHours()).slice(-2);
  var m = ("0" + now.getMinutes()).slice(-2);
  setTxt("hdrClock", h + ":" + m);
  setTxt("bigClock", h + ":" + m);
  try {{ setTxt("bigDate", now.toLocaleDateString("es-ES", {{weekday: "long", day: "numeric", month: "long"}})); }} catch (e) {{}}
}}

document.addEventListener("click", function(ev) {{
  var el = ev.target;
  while (el && el !== document.body) {{
    if (el.getAttribute) {{
      var tab = el.getAttribute("data-tab");
      if (tab) {{ goTab(tab); return; }}
      var dm = el.getAttribute("data-dockmode");
      if (dm) {{ setDockMode(dm); return; }}
      var th = el.getAttribute("data-theme");
      if (th) {{ setTheme(th); return; }}
      var act = el.getAttribute("data-act");
      if (act) {{ deckAct(act, el.getAttribute("data-arg") || "", el); return; }}
    }}
    el = el.parentNode;
  }}
}});

var volSlider = document.getElementById("volSlider");
if (volSlider) volSlider.onchange = function() {{
  deckAct("set_volume", String(volSlider.value), null);
}};

var fsBtn = document.getElementById("btnFs");
if (fsBtn) fsBtn.onclick = function() {{
  var el = document.documentElement;
  if (!document.fullscreenElement && !document.webkitFullscreenElement) {{
    if (el.requestFullscreen) el.requestFullscreen();
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  }} else {{
    if (document.exitFullscreen) document.exitFullscreen();
    else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
  }}
}};

var refBtn = document.getElementById("btnRefProcs");
if (refBtn) refBtn.onclick = loadProcs;
var bNo = document.getElementById("btnApprNo");
var bYes = document.getElementById("btnApprYes");
if (bNo) bNo.onclick = function() {{ sendApproval(false); }};
if (bYes) bYes.onclick = function() {{ sendApproval(true); }};
window.addEventListener("resize", moveDockLens);

try {{
  setDockMode(localStorage.getItem("leodeck_dock_mode") || "lens");
  setTheme(localStorage.getItem("leodeck_theme") || "sapphire");
}} catch (e) {{
  setDockMode("lens");
}}

tickClock(); loadTrack(); loadStats(); loadProcs(); loadApprovals();
setTimeout(moveDockLens, 120);
setInterval(tickClock, 5000);
setInterval(loadTrack, 6000);
setInterval(loadStats, 5000);
setInterval(loadProcs, 10000);
setInterval(loadApprovals, 2000);
"""
