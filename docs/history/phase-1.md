

### 06-kit-monetization — done (e8dab89)
- Has: kit/money/{ads,iap,analytics,consent,fake_providers}.gd (autoloads Consent, Analytics,
  Iap, Ads), kit/bridge/ads_replay.gd, kit_sync writes project/monetization.json; gate
  `monetization` (static scan, config sync, replay rules) in content+ stages; blank Hint button
  offers a rewarded video; Save gains stats/purchases/consent; kit 0.7.0
- Next step uses: sort template must call Ads.offer_rewarded / on_level_end only
- Run: python3 tools/verify.py <id> --only monetization
- Decision: D-026 opt-in by construction (offer_rewarded popup); rules re-checked in Python
