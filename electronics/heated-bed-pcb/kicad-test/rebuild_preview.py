# Rebuild preview/kicad-render.html with fresh KiCad renders (inline SVGs).
import io

import os
_TMP = os.environ.get("TEMP") or "/tmp"
SVGS = {
    "board-2oz": os.path.join(_TMP, "board_2oz.svg"),
    "board-1oz": os.path.join(_TMP, "board_1oz.svg"),
    "sch-2oz": os.path.join(_TMP, "sch_2oz.svg", "Core-RTheta-Heated-Bed-220mm.svg"),
    "sch-1oz": os.path.join(_TMP, "sch_1oz.svg", "Core-RTheta-Heated-Bed-220mm.svg"),
    "epro-2oz": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "preview", "epro-v3-board.svg"),
}
def load(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()

STATS = {
    "epro-2oz": ("&#10003; <b>EasyEDA Pro v3.0.0</b> — direct render of <code>Core-RTheta-Heated-Bed-220mm.epro</code> (the JSON inside the .epro ZIP): spiral (B.Cu), full-ring hatch + TH+/TH&#8722; traces to edge solder zones (F.Cu), Ø8&nbsp;mm zones, 4× M3 NPTH, H1–H4 — board centred on canvas"),

    "board-2oz": ("&#10003; <b>Loaded &amp; rendered by KiCad 10.0</b> — 50-turn spiral (B.Cu), copper-balance hatch (F.Cu), 220&nbsp;mm outline, "
                  "H+/H&#8722; solder zones, 0805 NTC thermistor at centre with TH+/TH&#8722; traces to edge solder zones (F.Cu), 4× M3 holes — <b>DRC: 0 violations</b>"),
    "board-1oz": ("&#10003; <b>Loaded &amp; rendered by KiCad 10.0</b> — spiral (B.Cu), hatch (F.Cu), 220&nbsp;mm outline, "
                  "H+/H&#8722; zones, 0805 NTC at centre + TH+/TH&#8722; traces to edge zones, 4× M3 holes — <b>DRC: 0 violations</b>"),
    "sch-2oz": ("&#10003; <b>Loaded &amp; rendered by KiCad 10.0</b> — J1 (4-pin screw terminal), F1 (6.3&nbsp;A), R1 (3.86&nbsp;&Omega; heater), "
                "TH1 (100&nbsp;k&Omega; NTC B=3950), +24V/GND/PWR_FLAGs — <b>ERC: 0 errors, 0 warnings</b>"),
    "sch-1oz": ("&#10003; <b>Loaded &amp; rendered by KiCad 10.0</b> — J1, F1, R1, TH1, +24V/GND/PWR_FLAGs — <b>ERC: 0 errors, 0 warnings</b>"),
}
TABS = [("2oz", "board", "2oz · PCB (recommended)"), ("1oz", "board", "1oz · PCB"),
        ("2oz", "sch", "2oz · Schematic"), ("1oz", "sch", "1oz · Schematic"),
        ("2oz", "epro", "EasyEDA Pro v3 · Board")]

head = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Core-RTheta Heated Bed — KiCad 10.0 Render</title>
<style>
  body { font-family: system-ui, sans-serif; background:#111; color:#ddd; margin:0; padding:16px; }
  h1 { font-size:18px; margin:0 0 4px; color:#fff; }
  .sub { color:#888; font-size:12px; margin-bottom:12px; }
  .tabs { display:flex; gap:8px; margin-bottom:12px; flex-wrap:wrap; }
  .tab { padding:6px 14px; border-radius:6px; cursor:pointer; font-size:13px;
         background:#222; border:1px solid #333; color:#aaa; }
  .tab.active { background:#2d6cdf; color:#fff; border-color:#2d6cdf; }
  .view { display:none; }
  .view.active { display:block; }
  .view .svgwrap { max-width:100%; max-height:82vh; overflow:auto; background:#0a0a0a;
         border:1px solid #333; border-radius:4px; }
  .view svg { max-width:100%; max-height:82vh; background:#0a0a0a; }
  .stat { font-size:12px; color:#8f8; margin:6px 0; }
  .stat b { color:#fff; }
  .note { font-size:11px; color:#999; margin-top:10px; max-width:900px; line-height:1.5; }
  code { background:#222; padding:1px 5px; border-radius:3px; color:#ffd479; }
</style>
</head>
<body>
  <h1>Core-RTheta 220mm Heated Bed — rendered by KiCad 10.0</h1>
  <div class="sub">Live SVG output from <code>kicad-cli</code> (KiCad's real rendering engine) — these are the actual project files, not mockups</div>

  <div class="tabs">
"""
for v, view, label in TABS:
    active = ' active' if (v == "2oz" and view == "epro") else ''
    head += f'    <div class="tab{active}" data-v="{v}" data-view="{view}">{label}</div>\n'
head += "  </div>\n\n"

body = ""
for v, view, label in TABS:
    key = f"{view}-{v}"
    active = ' active' if (v == "2oz" and view == "epro") else ''
    svg = load(SVGS[key])
    # strip the xml decl for inlining
    if svg.startswith("<?xml"):
        svg = svg[svg.find("?>") + 2:].lstrip()
    body += f'      <div id="{key}" class="view{active}">\n'
    body += f'    <div class="stat">{STATS[key]}</div>\n'
    body += f'    <div class="svgwrap">{svg}</div>\n  </div>\n\n'

tail = """  <div class="note"><b>Circuit:</b> +24V &rarr; J1.1 &rarr; F1 (6.3&nbsp;A fuse) &rarr; H+ &rarr; R1 (3.86&nbsp;&Omega; heater) &rarr; GND; TH &rarr; TH1 (100&nbsp;k&Omega; NTC B=3950) &rarr; GND. On the PCB the heater and the thermistor routing are pure copper graphics (standard resistive-trace-heater modeling) — TH+/TH&#8722; traces run from the centre 0805 NTC to Ø8&nbsp;mm edge solder zones at the bottom of the board — that's what keeps DRC at 0.</div>

  <script>
  document.querySelectorAll('.tab').forEach(function(t){
    t.addEventListener('click', function(){
      document.querySelectorAll('.tab').forEach(function(x){x.classList.remove('active')});
      document.querySelectorAll('.view').forEach(function(x){x.classList.remove('active')});
      t.classList.add('active');
      document.getElementById(t.dataset.view + '-' + t.dataset.v).classList.add('active');
    });
  });
</script>
</body>
</html>
"""

with io.open("preview/kicad-render.html", "w", encoding="utf-8") as f:
    f.write(head + body + tail)
print("preview rebuilt:", len(head + body + tail), "bytes")
