

### 04b-style-sheet — done (eee76d5)
- Has: tools/style.py (load, check, off_palette, resolve, contrast, luminance; verify uses
  them); assets.check runs style checks (required from polish); asset_add rejects
  off-palette SVGs; scaffold design/style.json; templates/sort template.json "style"
- tide-pools: design/style.json (11 art colors, 3 contrast pairs), 16 SVGs pass
- Run: python3 tools/style.py <id>
- Decision: D-044. Open/issue: colors set in GDScript (BEACH_TINTS, modulate) are not
  checked, only SVG files
