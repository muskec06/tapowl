

### 01-template-contract — done (18bc766)
- Has: templates/README.md (template contract); tools/test_templates.py (built(),
  has_levels(), contract checks, headless BASE_GATES + LEVEL_GATES per template);
  kit 0.9.7 bridge/levels_dump.gd (generator summary() or scalars); levels.columns()
- Next step uses: the contract table and rules functions; test_templates picks up
  templates/block automatically once it has project/
- Run: python3 -m unittest discover -s tools -q (test_templates)
- Decision: D-046. Fixed: sort template HINT_TEXT used "→" (not in the kit font)
- Open/issue: tide-pools stays on kit 0.9.6 (bridge-only change; sync with its next step)
