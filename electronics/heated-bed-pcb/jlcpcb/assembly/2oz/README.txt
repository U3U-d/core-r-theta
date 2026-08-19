Core-RTheta Heated Bed 220mm - JLCPCB Assembly Package (2oz variant)
====================================================================

This folder is the complete file set for a JLCPCB order with SMT assembly.
It was generated from the validated KiCad project (kicad-project/2oz/) with
kicad-cli 10.0.5 on Aug 18, 2026 (hatch now covers the full plate).

FILES
-----
Core-RTheta-Heated-Bed-220mm-top_cu.gtl     Top copper (balancing hatch)
Core-RTheta-Heated-Bed-220mm-bottom_cu.gbl  Bottom copper (heater spiral)
Core-RTheta-Heated-Bed-220mm-F_Mask.gts     Top solder mask
Core-RTheta-Heated-Bed-220mm-B_Mask.gbs     Bottom solder mask
Core-RTheta-Heated-Bed-220mm-F_Silkscreen.gto  Top silkscreen
Core-RTheta-Heated-Bed-220mm-B_Silkscreen.gbo  Bottom silkscreen
Core-RTheta-Heated-Bed-220mm-F_Paste.gtp    Top solder paste (for assembly)
Core-RTheta-Heated-Bed-220mm-B_Paste.gbp    Bottom solder paste
Core-RTheta-Heated-Bed-220mm-Edge_Cuts.gm1  Board outline (220 mm round)
Core-RTheta-Heated-Bed-220mm.drl            NC drill (4x M3 holes)
Core-RTheta-Heated-Bed-220mm-BOM.csv        Assembly BOM (LCSC part numbers)
Core-RTheta-Heated-Bed-220mm-CPL.csv        Pick and place file
Core-RTheta-Heated-Bed-220mm-pos.csv        Raw KiCad position export (reference)

HOW TO ORDER
------------
1. Go to jlcpcb.com -> Order now.
2. Upload the gerber/drill files (or this whole zip) for PCB fabrication.
3. Enable SMT Assembly, upload BOM.csv and CPL.csv when asked.
4. Confirm the part list. The only part is TH1 (NTC 100K B=3950, 0805).
   The BOM carries the verified LCSC number C919175 (Sunlord
   SDNT2012X104F3950FTF, 0805, 100K, B=3950, in stock), so it should
   auto-resolve with 5/5 matched. If it does not, search C919175 in the
   part box. Backup in stock: C2892545 (KNTC0603/100KF3950, 0603 package,
   fits the 0805 pads). All other items in the raw pos.csv (R1) are copper
   artwork, not components, and must NOT be added to the assembly.
5. Run the DFM check and verify TH1 lands at the board centre (110, 110)
   relative to the board origin at the bottom-left of the 220 mm outline.

COST HONESTY
------------
This board has exactly ONE soldered component. JLCPCB SMT assembly has a 5
board minimum plus a setup fee, so it is likely cheaper to hand solder the
thermistor. The files are complete either way. The paste layer is included
so a stencil can be cut if you do order assembly.

COORDINATES
-----------
The board outline spans exactly (0,0) to (220,220) in the gerbers, so the
CPL coordinates are correct whether JLCPCB uses the gerber-native origin or
the bottom-left of the outline: either way, TH1 sits at the board centre
(110, 110), rotation 0, top layer.

EasyEDA note: the EasyEDA Pro project (Core-RTheta-Heated-Bed-220mm.epro)
is script generated. Open it in EasyEDA Pro and run DRC before using it as
the source of truth. The KiCad project is the validated source.
