#!/usr/bin/env python3
"""Unified live approval queue for LeoraDeck (Aitana NOCA approvals + Antigravity/LeoraOS interactive prompts)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import time
import uuid

AITANA_APPROVALS = Path("/tmp/aitana_approvals.json")
DECK_PROMPTS = Path("/tmp/leoradeck_prompts.json")


def _read_list(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except Exception:
        return []


def _write_list(path: Path, items: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(path)


def list_pending_approvals() -> list[dict]:
    """Return active pending approvals from BOTH Aitana NOCA and LeoraDeck/Antigravity prompts."""
    now = time.time()
    out: list[dict] = []
    for src, path in (("aitana", AITANA_APPROVALS), ("antigravity", DECK_PROMPTS)):
        for it in _read_list(path):
            if it.get("status") != "pending":
                continue
            if float(it.get("expires_at", 0) or 0) <= now:
                continue
            out.append({
                "id": str(it.get("id") or ""),
                "source": str(it.get("source") or src),
                "title": str(it.get("action") or it.get("title") or "Solicitud de aprobación"),
                "detail": str(it.get("command") or it.get("detail") or ""),
                "created_at": it.get("created_at", now),
            })
    out.sort(key=lambda x: float(x.get("created_at", 0)), reverse=True)
    return out[:8]


def create_deck_prompt(title: str, detail: str = "", *, source: str = "antigravity", ttl_sec: int = 180) -> dict:
    """Push an approval question to LeoraDeck so the user can tap Permitir / Rechazar on their phone."""
    now = time.time()
    req_id = "ag_" + uuid.uuid4().hex[:8]
    entry = {
        "id": req_id,
        "source": source,
        "title": str(title or "Confirmación requerida")[:90],
        "detail": str(detail or "")[:240],
        "status": "pending",
        "created_at": round(now, 2),
        "expires_at": round(now + max(30, int(ttl_sec)), 2),
    }
    cur = [x for x in _read_list(DECK_PROMPTS) if float(x.get("expires_at", 0) or 0) > now][-12:]
    cur.append(entry)
    _write_list(DECK_PROMPTS, cur)
    return entry


def resolve_any_approval(req_id: str, allow: bool) -> dict:
    """Resolve an approval by ID across both Aitana NOCA and LeoraDeck/Antigravity queues."""
    rid = str(req_id or "").strip()
    if not rid:
        return {"ok": False, "msg": "ID de aprobación vacío."}

    # 1. Check Antigravity / LeoraDeck prompt queue first if prefixed
    prompts = _read_list(DECK_PROMPTS)
    for it in prompts:
        if it.get("id") == rid:
            it["status"] = "allowed" if allow else "denied"
            it["resolved_at"] = round(time.time(), 2)
            _write_list(DECK_PROMPTS, prompts)
            return {
                "ok": True,
                "id": rid,
                "status": it["status"],
                "msg": "✓ Aprobado desde LeoraDeck" if allow else "✕ Rechazado desde LeoraDeck",
            }

    # 2. Resolve in Aitana (via D-Bus if online, else direct file fallback)
    try:
        import leora_phonebox
        res = leora_phonebox.resolve_approval(rid, allow)
        if res.get("ok"):
            return {
                "ok": True,
                "id": rid,
                "status": (res.get("approval") or {}).get("status", "allowed" if allow else "denied"),
                "msg": "✓ Permiso concedido a Aitana" if allow else "✕ Acción de Aitana bloqueada",
            }
    except Exception:
        pass

    ait_items = _read_list(AITANA_APPROVALS)
    for it in ait_items:
        if it.get("id") == rid:
            it["status"] = "allowed" if allow else "denied"
            it["resolved_at"] = round(time.time(), 2)
            _write_list(AITANA_APPROVALS, ait_items)
            return {
                "ok": True,
                "id": rid,
                "status": it["status"],
                "msg": "✓ Permiso concedido a Aitana" if allow else "✕ Acción de Aitana bloqueada",
            }
    return {"ok": False, "msg": "Solicitud expirada o ya resuelta."}


def wait_for_prompt_decision(req_id: str, timeout_sec: float = 120.0) -> dict:
    """Block until the user taps Permitir/Rechazar on LeoraDeck (used by CLI helper `leodeck-ask`)."""
    deadline = time.monotonic() + max(5.0, float(timeout_sec))
    while time.monotonic() < deadline:
        for it in _read_list(DECK_PROMPTS):
            if it.get("id") == req_id and it.get("status") in ("allowed", "denied"):
                return {"ok": True, "id": req_id, "approved": it["status"] == "allowed", "status": it["status"]}
        time.sleep(0.4)
    return {"ok": False, "id": req_id, "approved": False, "status": "timeout"}
