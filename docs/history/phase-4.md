

### 05-licensed-font — done (51ae313)
- Has: kit 0.9.5 kit/ui/fonts (nunito.ttf: Nunito 700 subset 30 KB, OFL.txt, fonts.json,
  .import); UI.load_font() → theme default + ThemeDB.fallback_font; tools/font.py (build,
  cmap, missing, check_project); gate_i18n fails on glyphs the kit font lacks
- Next step uses: font.cmap(path), font.missing(texts, points), kit/ui/fonts/fonts.json
- Run: python3 tools/font.py check [<id>] | build <source.ttf> (fonttools 4.55.3, dev only)
- Decision: D-045. tide-pools hint text lost "→" (not in Nunito); web download +20 KB
- Open/issue: source fetched from google/fonts main (sha256 pinned in fonts.json)
