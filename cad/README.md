# CAD — how this folder is organized

No original files were deleted. Everything here is a **copy** of files from
`~/Downloads`, which remains untouched.

- `step/` — canonical STEP exports (latest version of each part, by file mtime)
- `stl/` — canonical STL exports (latest version of each part, by file mtime)
- `step/vendor-parts/` — downloaded COTS part models (motors/gears, 9 files)
- `_archive/` — older duplicates of the canonical parts (kept for history)
- `_unfiled/` — parts whose purpose I could not confirm; see
  `../CONSOLIDATION-REPORT.md` §"Needs your decision"

## Known caveats

- "Latest by mtime" is a heuristic. If a newer export is not the one you
  actually used, move it into `_archive/` and promote the right one.
- `Core R Theta Assembly Copy 1 Copy 1.stl` is **454 MB** and
  `Mk2 V9.stl` / `wheel-assembly … v8_1.stl` are tens of MB each. These exceed
  GitHub's 100 MB file limit — keep them out of git or attach them to a
  Release/LFS.
- Onshape `.goo` exports for the pulleys were left out of the repo (large,
  duplicative); the source CAD (Fusion `.f3z` / Onshape) should be archived
  separately from the git repo.
