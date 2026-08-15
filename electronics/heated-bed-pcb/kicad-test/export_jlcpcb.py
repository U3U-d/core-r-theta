# Export JLCPCB-ready Gerbers (7 fab layers) for both variants, rename to JLCPCB Protel names, zip.
import os, re, subprocess, shutil, zipfile

K = r"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
ROOT = "jlcpcb"
PN = "Core-RTheta-Heated-Bed-220mm"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts"

RENAME = {
    "top_cu": "F_Cu.GTL",
    "bottom_cu": "B_Cu.GBL",
    "F_Mask": "F_Mask.GTS",
    "B_Mask": "B_Mask.GBS",
    "F_Silkscreen": "F_SilkS.GTO",
    "B_Silkscreen": "B_SilkS.GBO",
    "Edge_Cuts": "Edge_Cuts.GKO",
}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout + r.stderr

for v in ("1oz", "2oz"):
    pcb = f"kicad-project/{v}/{PN}.kicad_pcb"
    outdir = os.path.join(ROOT, v)
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    os.makedirs(outdir)
    run([K, "pcb", "export", "gerbers", "--layers", LAYERS, "--output", outdir, pcb])
    run([K, "pcb", "export", "drill", "--output", outdir, pcb])
    for f in list(os.listdir(outdir)):
        if f.endswith(".gbrjob"):
            os.remove(os.path.join(outdir, f))
            continue
        base, ext = os.path.splitext(f)
        stem = base[len(PN) + 1:] if base.startswith(PN + "-") else base
        if stem in RENAME:
            os.rename(os.path.join(outdir, f), os.path.join(outdir, f"{PN}-{RENAME[stem]}"))
        elif ext.lower() == ".drl" and stem == PN:
            os.rename(os.path.join(outdir, f), os.path.join(outdir, f"{PN}.TXT"))
    readme = f"""Core-RTheta Heated Bed 220mm - JLCPCB fabrication files ({v})

Board: 220mm round, 2-layer FR-4, 1.6mm, HASL(lead-free)
Heater: Archimedean spiral on B.Cu ({v}); copper-balance hatch on F.Cu
Thermistor: 0805 NTC at centre, TH+/TH- traces to edge solder zones on F.Cu
Solder points: H+ / H- (B.Cu zones at spiral ends), TH+ / TH- (F.Cu zones at bottom edge)

Files:
  {PN}-F_Cu.GTL    front copper (hatch)
  {PN}-B_Cu.GBL    back copper (heater spiral)
  {PN}-F_Mask.GTS  front soldermask
  {PN}-B_Mask.GBS  back soldermask
  {PN}-F_SilkS.GTO front silkscreen
  {PN}-B_SilkS.GBO back silkscreen
  {PN}-Edge_Cuts.GKO  board outline (220mm round)
  {PN}.TXT         drill: 4x 3.2mm NPTH (M3) on 200mm bolt circle

JLCPCB options: 2 layers, FR-4, 1.6mm, copper {v}, HASL(lead-free),
green soldermask. DRC-clean source (0 violations, KiCad 10.0).
"""
    with open(os.path.join(outdir, "README.txt"), "w", encoding="utf-8") as f:
        f.write(readme)
    zpath = os.path.join(ROOT, f"{PN}-JLCPCB-{v}.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(outdir)):
            z.write(os.path.join(outdir, f), arcname=f)
    print(v, "->", zpath)
    for f in sorted(os.listdir(outdir)):
        print("   ", f)
