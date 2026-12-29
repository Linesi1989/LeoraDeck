#!/usr/bin/env python3
"""LeoraDeck Pro — Liquid Glass & PhoneBox Desktop Companion Stylesheet (100% zero-CDN, ES5-era Flexbox safe)."""
from __future__ import annotations

LEODECK_CSS = """
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;}
html,body{margin:0;padding:0;width:100%;height:100%;background:#05070e;color:#f8fafc;
  font-family:-apple-system,BlinkMacSystemFont,Roboto,"Segoe UI",sans-serif;overflow:hidden;}
.shell{display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;
  width:100%;height:100%;position:relative;overflow:hidden;
  background:radial-gradient(circle at 18% 8%,#142142 0%,#060913 54%),
  radial-gradient(circle at 86% 90%,#1e1338 0%,transparent 52%);}
.main-col{display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;-webkit-flex:1;flex:1;min-width:0;min-height:0;overflow:hidden;}
body.th-obsidian .shell{background:radial-gradient(circle at 20% 10%,#1f1c14 0%,#070709 56%),radial-gradient(circle at 85% 88%,#1b160d 0%,transparent 50%);}
body.th-emerald .shell{background:radial-gradient(circle at 18% 10%,#092622 0%,#040c0c 56%),radial-gradient(circle at 84% 88%,#0e1d36 0%,transparent 52%);}
body.th-amber .shell{background:radial-gradient(circle at 22% 10%,#2b170b 0%,#090608 56%),radial-gradient(circle at 82% 88%,#241029 0%,transparent 52%);}
.shell:before{content:"";position:absolute;inset:0;pointer-events:none;opacity:.22;
  background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);
  background-size:28px 28px;}
/* TOP STATUS BAR */
.topbar{position:relative;z-index:2;display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;
  -webkit-justify-content:space-between;justify-content:space-between;
  padding:8px 12px 6px;border-bottom:1px solid rgba(255,255,255,.10);
  background:rgba(8,11,20,.78);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px);
  -webkit-flex-shrink:0;flex-shrink:0;}
.brand{display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;font-size:13px;font-weight:800;letter-spacing:.3px;}
.brand-ico{width:19px;height:19px;border-radius:6px;margin-right:6px;object-fit:contain;}
.led{width:8px;height:8px;border-radius:50%;background:#30D158;margin-right:7px;box-shadow:0 0 10px #30D158;}
.stats-mini{font-size:10.5px;font-weight:700;color:#bae6fd;background:rgba(255,255,255,.06);
  border:1px solid rgba(255,255,255,.10);border-radius:99px;padding:3px 9px;}
.tb-btn{background:rgba(255,255,255,.10);color:#e2e8f0;border:1px solid rgba(255,255,255,.18);
  border-radius:10px;padding:5px 9px;font-size:11px;font-weight:700;margin-left:6px;cursor:pointer;
  transition:background .16s ease,transform .12s ease;}
.tb-btn:active{background:#0A84FF;color:#fff;-webkit-transform:scale(.94);transform:scale(.94);}
/* AMBIENT PHONEBOX NOW-PLAYING STRIP WITH BLURRED ART + LIVE EQ */
.np-strip{position:relative;z-index:2;display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;
  padding:7px 12px;background:rgba(15,23,42,.56);border-bottom:1px solid rgba(255,255,255,.09);
  overflow:hidden;-webkit-flex-shrink:0;flex-shrink:0;}
.np-blur{position:absolute;inset:-18px;background-size:cover;background-position:center;
  opacity:.24;-webkit-filter:blur(20px) saturate(1.4);filter:blur(20px) saturate(1.4);pointer-events:none;}
.np-art{position:relative;z-index:1;width:36px;height:36px;border-radius:10px;object-fit:cover;background:#1e293b;
  border:1px solid rgba(255,255,255,.24);box-shadow:0 4px 12px rgba(0,0,0,.45);
  margin-right:10px;-webkit-flex-shrink:0;flex-shrink:0;}
.np-txt{position:relative;z-index:1;min-width:0;-webkit-flex:1;flex:1;}
.np-t{font-size:12px;font-weight:800;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.np-s{font-size:10.5px;color:#34D399;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.eq-bars{position:relative;z-index:1;display:-webkit-flex;display:flex;-webkit-align-items:flex-end;align-items:flex-end;
  height:16px;margin-left:8px;opacity:.85;}
.eq-bars i{display:block;width:3px;margin:0 1.2px;border-radius:2px;background:#38BDF8;height:6px;
  animation:eqBounce 1.1s ease-in-out infinite;}
.eq-bars i:nth-child(2){animation-delay:.22s;background:#fde047;}
.eq-bars i:nth-child(3){animation-delay:.46s;background:#34D399;}
.eq-bars.paused i{animation:none;height:4px;opacity:.45;}
@keyframes eqBounce{0%,100%{height:4px;}50%{height:15px;}}
.hdr-clk{position:relative;z-index:1;font-size:13px;font-weight:800;color:#f8fafc;margin-left:9px;
  font-variant-numeric:tabular-nums;}
/* MAIN STAGE */
.stage{position:relative;z-index:2;-webkit-flex:1;flex:1;overflow:hidden;padding:10px 10px 6px;}
.page{display:none;width:100%;height:100%;}
.page.on{display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;}
/* TACTILE LIQUID GLASS KEYCAP MATRIX */
.deck-grid{display:-webkit-flex;display:flex;-webkit-flex-wrap:wrap;flex-wrap:wrap;
  -webkit-align-content:stretch;align-content:stretch;-webkit-justify-content:space-between;justify-content:space-between;
  width:100%;height:100%;}
.kc{position:relative;width:31.8%;height:23.4%;margin:0.75% 0;
  background:linear-gradient(165deg,rgba(255,255,255,.15) 0%,rgba(22,30,48,.76) 36%,rgba(8,12,22,.92) 100%);
  border:1px solid rgba(255,255,255,.20);border-radius:18px;color:#f8fafc;
  -webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);
  display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;
  -webkit-align-items:center;align-items:center;-webkit-justify-content:center;justify-content:center;
  padding:5px 4px 9px;cursor:pointer;overflow:hidden;min-width:0;min-height:0;
  transition:transform .13s cubic-bezier(.16,1,.3,1),box-shadow .16s ease,background .16s ease;}
.kc:before{content:"";position:absolute;top:0;left:10%;right:10%;height:1px;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);pointer-events:none;}
.kc:active,.kc.hit{-webkit-transform:scale(.92);transform:scale(.92);
  background:linear-gradient(165deg,rgba(56,189,248,.36) 0%,rgba(10,132,255,.32) 100%);}
.kc-ico{font-size:24px;line-height:1.1;margin-bottom:3px;}
.kc-svg{width:36px;height:36px;max-width:52%;max-height:52%;object-fit:contain;border-radius:10px;margin-bottom:4px;
  -webkit-filter:drop-shadow(0 4px 8px rgba(0,0,0,.50));filter:drop-shadow(0 4px 8px rgba(0,0,0,.50));}
.kc-pill{width:38px;height:38px;max-width:52%;max-height:52%;border-radius:12px;border:1px solid rgba(255,255,255,.26);
  margin-bottom:4px;display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;
  -webkit-justify-content:center;justify-content:center;box-shadow:inset 0 1px 0 rgba(255,255,255,.35);}
.kc-gly{width:20px;height:20px;display:block;}
.kc-lbl{font-size:10.5px;font-weight:700;color:#f1f5f9;letter-spacing:.15px;text-align:center;
  max-width:95%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.15;}
.kc-bdg{position:absolute;top:5px;right:6px;font-size:9.5px;font-weight:800;color:#bae6fd;
  background:rgba(10,15,30,.84);padding:1px 5px;border-radius:6px;border:1px solid rgba(255,255,255,.16);}
.kc-led{position:absolute;left:24%;right:24%;bottom:5px;height:3px;border-radius:3px;opacity:.9;}
/* PHONEBOX TELEMETRY RING GAUGES & LIQUID GLASS CARDS */
.scroll-box{-webkit-flex:1;flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding-bottom:6px;}
.card{background:linear-gradient(165deg,rgba(255,255,255,.09),rgba(12,18,34,.82));
  border:1px solid rgba(255,255,255,.15);border-radius:20px;padding:13px;margin-bottom:10px;
  -webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);
  box-shadow:0 10px 28px rgba(0,0,0,.38),inset 0 1px 0 rgba(255,255,255,.18);}
.gauge-grid{display:-webkit-flex;display:flex;-webkit-flex-wrap:wrap;flex-wrap:wrap;
  -webkit-justify-content:space-between;justify-content:space-between;margin-bottom:8px;}
.g-box{width:23.8%;background:rgba(6,10,20,.65);border:1px solid rgba(255,255,255,.11);
  border-radius:16px;padding:8px 4px 6px;text-align:center;}
.g-svg{width:62px;height:62px;display:block;margin:0 auto;}
.g-bg{fill:none;stroke:rgba(255,255,255,.11);stroke-width:6;}
.g-arc{fill:none;stroke:#38BDF8;stroke-width:6;stroke-linecap:round;
  transition:stroke-dashoffset .45s ease,stroke .3s ease;}
.g-val{font-size:12px;font-weight:800;fill:#ffffff;font-family:inherit;}
.g-lbl{font-size:9.5px;font-weight:800;color:#94a3b8;text-transform:uppercase;letter-spacing:.5px;margin-top:3px;}
.vol-wrap{display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;margin:8px 0 4px;}
.vol-wrap span{font-size:11px;font-weight:800;color:#cbd5e1;width:54px;}
.vol-rng{-webkit-flex:1;flex:1;accent-color:#38BDF8;height:6px;cursor:pointer;}
.chip-row{display:-webkit-flex;display:flex;-webkit-flex-wrap:wrap;flex-wrap:wrap;margin-top:6px;}
.chip{background:rgba(255,255,255,.08);color:#cbd5e1;border:1px solid rgba(255,255,255,.15);
  border-radius:99px;padding:5px 10px;font-size:10.5px;font-weight:700;margin:0 6px 6px 0;cursor:pointer;
  transition:all .16s ease;}
.chip.on{background:rgba(253,224,71,.22);border-color:#fde047;color:#fef08a;box-shadow:0 0 12px rgba(250,204,21,.25);}
.big-clock{font-size:62px;font-weight:900;text-align:center;letter-spacing:2px;color:#fff;line-height:1.05;
  margin:8px 0 4px;text-shadow:0 4px 24px rgba(56,189,248,.35);font-variant-numeric:tabular-nums;}
.big-date{font-size:13px;text-align:center;color:#93c5fd;margin-bottom:14px;text-transform:capitalize;}
.meter-row{display:-webkit-flex;display:flex;-webkit-justify-content:space-between;justify-content:space-between;font-size:11.5px;color:#cbd5e1;margin:7px 0 3px;}
.proc{display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;-webkit-justify-content:space-between;justify-content:space-between;
  padding:8px 0;border-bottom:1px solid rgba(255,255,255,.08);font-size:12px;}
.kill-btn{background:linear-gradient(135deg,#FF453A,#dc2626);color:#fff;border:none;border-radius:9px;
  padding:6px 11px;font-weight:800;font-size:12px;cursor:pointer;}
/* FLOATING LIQUID GLASS NAVIGATION DOCK — 4 VIDEO MODES (01 Glass Lens, 02 Hop, 03 Liquid Notch, 04 Name Pill) */
.dock-wrap{position:relative;z-index:4;padding:6px 12px 10px;-webkit-flex-shrink:0;flex-shrink:0;}
.dock{position:relative;display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;
  height:56px;padding:4px 6px;border-radius:28px;
  background:linear-gradient(180deg,rgba(255,255,255,.13) 0%,rgba(14,18,32,.84) 100%);
  border:1px solid rgba(255,255,255,.24);
  -webkit-backdrop-filter:blur(22px) saturate(160%);backdrop-filter:blur(22px) saturate(160%);
  box-shadow:0 12px 30px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.32);}
.dock-lens{position:absolute;top:5px;bottom:5px;left:6px;width:24%;border-radius:22px;pointer-events:none;
  background:linear-gradient(180deg,rgba(255,255,255,.24) 0%,rgba(253,224,71,.12) 100%);
  border:1px solid rgba(255,255,255,.42);
  box-shadow:0 6px 18px rgba(0,0,0,.35),inset 0 1px 1px rgba(255,255,255,.55);
  transition:left .28s cubic-bezier(.22,1,.36,1),width .28s cubic-bezier(.22,1,.36,1),opacity .2s ease;}
.dock button{position:relative;z-index:2;-webkit-flex:1;flex:1;height:100%;background:transparent;border:none;
  color:#94a3b8;font-size:10.5px;font-weight:800;padding:4px 2px;cursor:pointer;border-radius:22px;
  display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;
  -webkit-align-items:center;align-items:center;-webkit-justify-content:center;justify-content:center;
  transition:color .22s ease,transform .24s cubic-bezier(.22,1,.36,1),flex .24s ease;}
.dock-ico{width:19px;height:19px;display:block;margin-bottom:2px;object-fit:contain;border-radius:5px;
  transition:transform .24s cubic-bezier(.22,1,.36,1),filter .2s ease;}
.dock-lbl{line-height:1.1;white-space:nowrap;}
.dock button.on{color:#fde047;}
.dock button.on .dock-ico{-webkit-filter:drop-shadow(0 0 8px rgba(253,224,71,.75));filter:drop-shadow(0 0 8px rgba(253,224,71,.75));}
/* Mode 02: Hop — glowing golden floating orb hops above the dock */
.dock.mode-hop .dock-lens{opacity:0;}
.dock.mode-hop button.on{-webkit-transform:translateY(-14px);transform:translateY(-14px);}
.dock.mode-hop button.on .dock-ico{width:22px;height:22px;padding:4px;border-radius:50%;
  background:radial-gradient(circle at 30% 25%,#fef08a,#eab308);box-shadow:0 6px 18px rgba(250,204,21,.65);
  border:2px solid #fffbeb;}
/* Mode 03: Liquid Notch — glowing rimmed orb cradled at top notch */
.dock.mode-notch .dock-lens{opacity:0;}
.dock.mode-notch button.on{-webkit-transform:translateY(-10px);transform:translateY(-10px);}
.dock.mode-notch button.on .dock-ico{width:24px;height:24px;padding:4px;border-radius:50%;
  background:rgba(15,23,42,.95);border:2px solid #fde047;box-shadow:0 0 0 4px rgba(5,7,14,.92),0 0 18px rgba(250,204,21,.65);}
/* Mode 04: Name Pill — active tab expands into horizontal glass capsule showing icon + text */
.dock.mode-pill .dock-lens{opacity:0;}
.dock.mode-pill button{-webkit-flex-direction:row;flex-direction:row;}
.dock.mode-pill button .dock-lbl{display:none;margin-left:6px;font-size:12px;}
.dock.mode-pill button .dock-ico{margin-bottom:0;}
.dock.mode-pill button.on{-webkit-flex:1.9;flex:1.9;
  background:linear-gradient(180deg,rgba(255,255,255,.20) 0%,rgba(250,204,21,.16) 100%);
  border:1px solid rgba(253,224,71,.50);box-shadow:inset 0 1px 1px rgba(255,255,255,.45);}
.dock.mode-pill button.on .dock-lbl{display:inline;}
/* RESPONSIVE BREAKPOINTS */
@media (max-width:360px),(max-height:580px){
  .topbar{padding:5px 8px 4px;} .brand{font-size:11.5px;} .stats-mini{font-size:9px;padding:2px 6px;}
  .np-strip{padding:4px 8px;} .np-art{width:26px;height:26px;border-radius:7px;}
  .stage{padding:6px 6px 2px;} .kc{border-radius:13px;padding:3px 2px 6px;}
  .kc-svg,.kc-pill{width:26px;height:26px;border-radius:8px;margin-bottom:2px;} .kc-gly{width:15px;height:15px;}
  .kc-lbl{font-size:9.2px;} .dock-wrap{padding:4px 8px 6px;} .dock{height:46px;}
  .g-svg{width:48px;height:48px;} .g-val{font-size:10.5px;}
}
/* APPROVAL OVERLAY (AITANA + ANTIGRAVITY LIVE GATEKEEPER) */
.appr-badge{display:none;background:#ef4444;color:#fff;font-size:10px;font-weight:900;padding:2px 7px;border-radius:99px;margin-left:6px;box-shadow:0 0 12px rgba(239,68,68,.7);}
.appr-badge.on{display:inline-block;}
.appr-ov{display:none;position:fixed;inset:0;z-index:80;background:rgba(4,7,15,.82);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);
  -webkit-align-items:center;align-items:center;-webkit-justify-content:center;justify-content:center;padding:16px;}
.appr-ov.on{display:-webkit-flex;display:flex;}
.appr-box{width:100%;max-width:540px;background:linear-gradient(165deg,rgba(30,41,59,.96),rgba(10,15,28,.98));
  border:2px solid rgba(250,204,21,.65);border-radius:24px;padding:18px 20px;box-shadow:0 22px 60px rgba(0,0,0,.75);}
.appr-src{display:inline-block;font-size:10.5px;font-weight:900;letter-spacing:.7px;text-transform:uppercase;
  color:#fef08a;background:rgba(250,204,21,.16);border:1px solid rgba(250,204,21,.45);border-radius:99px;padding:3px 10px;margin-bottom:8px;}
.appr-title{font-size:19px;font-weight:900;color:#fff;margin-bottom:6px;line-height:1.2;}
.appr-det{font-size:13px;color:#cbd5e1;background:rgba(0,0,0,.38);border:1px solid rgba(255,255,255,.12);
  border-radius:12px;padding:10px 12px;margin-bottom:14px;max-height:92px;overflow-y:auto;word-break:break-word;font-family:monospace;}
.appr-btns{display:-webkit-flex;display:flex;gap:12px;}
.appr-btn{-webkit-flex:1;flex:1;border:none;border-radius:16px;padding:15px 14px;font-size:16px;font-weight:900;color:#fff;cursor:pointer;
  transition:transform .12s ease;}
.appr-btn:active{-webkit-transform:scale(.95);transform:scale(.95);}
.appr-no{background:linear-gradient(135deg,#ef4444,#b91c1c);box-shadow:0 8px 22px rgba(239,68,68,.38);}
.appr-yes{background:linear-gradient(135deg,#10b981,#059669);box-shadow:0 8px 22px rgba(16,185,129,.42);}
/* LANDSCAPE-FIRST STREAM DECK CONSOLE (Left Dock Rail + Full-Height 4x3 Keycap Matrix) */
@media (orientation:landscape){
  .shell{-webkit-flex-direction:row;flex-direction:row;}
  .dock-wrap{-webkit-order:-1;order:-1;width:74px;height:100%;padding:8px 4px 8px 8px;display:-webkit-flex;display:flex;}
  .dock{-webkit-flex-direction:column;flex-direction:column;width:100%;height:100%;padding:8px 4px;border-radius:22px;}
  .dock-lens{display:none;}
  .dock button{width:100%;height:auto;-webkit-flex:1;flex:1;margin:2px 0;border-radius:16px;}
  .dock button.on{background:linear-gradient(180deg,rgba(255,255,255,.22),rgba(250,204,21,.16));border:1px solid rgba(253,224,71,.48);}
  .dock.mode-hop button.on,.dock.mode-notch button.on{-webkit-transform:none;transform:none;}
  .dock.mode-pill button{-webkit-flex-direction:column;flex-direction:column;}
  .dock.mode-pill button .dock-lbl{display:block;margin-left:0;font-size:9.5px;}
  .main-col{display:-webkit-flex;display:flex;-webkit-flex-direction:column;flex-direction:column;-webkit-flex:1;flex:1;min-width:0;height:100%;}
  .topbar{padding:5px 12px;}
  .np-strip{padding:4px 12px;}
  .np-art{width:26px;height:26px;border-radius:8px;}
  .stage{padding:6px 10px 8px;}
  .kc{width:24%;height:31.2%;margin:0.55% 0;border-radius:16px;padding:4px 4px 7px;}
  .kc-svg,.kc-pill{width:32px;height:32px;margin-bottom:3px;border-radius:10px;} .kc-gly{width:18px;height:18px;}
  .kc-lbl{font-size:10.5px;}
}
@media (orientation:landscape) and (max-height:400px){
  .np-strip{display:none;} .topbar{padding:4px 10px;} .dock-wrap{width:64px;padding:6px 3px 6px 6px;}
  .kc-svg,.kc-pill{width:26px;height:26px;} .kc-lbl{font-size:9.5px;}
}
@media (min-width:700px) and (min-height:560px){
  .stage{padding:12px 14px 8px;} .kc{border-radius:20px;padding:8px 8px 10px;}
  .kc-svg,.kc-pill{width:44px;height:44px;border-radius:13px;margin-bottom:5px;} .kc-gly{width:24px;height:24px;}
  .kc-lbl{font-size:12.5px;} .g-svg{width:74px;height:74px;}
}
"""
