

### 05-kit-i18n — done (30294f4)
- Has: kit/i18n/i18n.gd (I18n), kit/i18n/{en,tr}.po (KIT_* keys), kit settings screen with
  Flow kit-screen fallback and `Flow.reload()`, kit/bridge/i18n_measure.gd; i18n gate checks
  placeholders and 390x844 layout; toast label no longer wraps (bug found by the gate); kit 0.6.0
- Next step uses: kit screens dir for any kit-provided popup/screen; KIT_ keys for kit text
- Run: python3 tools/verify.py <id> --only i18n
- Decision: D-025 KIT_ key prefix; layout check by building screens per locale headless
