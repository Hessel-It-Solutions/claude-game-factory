# Gate G6: release candidate in the stores

Loaded by gf-gate for G6 only. The build the user will submit.

## Required (a failure is a BLOCKER)

- [ ] **G5 approved** in STATE.md, and no blocker or high bug opened since (gf-bugs).
- [ ] **Signed release build**: AAB for Google Play (and an IPA if iOS is in scope) built
  from the checked commit, with the release keystore (never the debug one), version code
  and version name bumped. Owner: gf-mobile.
- [ ] **Tests green, run now** on the release commit: GUT suite and every level bot.
- [ ] **Installed and played on a phone** from the release build (not the debug APK). Ask
  the user; no answer is NOT ASSESSED.
- [ ] **Store listing complete** in `store/` (gf-release): title, short and full
  description in every launch language, icon, feature graphic, screenshots, age rating
  answers, privacy policy URL.
- [ ] **Permissions and monetization**: the manifest asks only what the game uses; ads and
  IAP (if any) use the official plugins and were tested in test mode.
- [ ] **No text in the wrong language** in any launch locale (a capture pass per locale).

## Recommended (a failure is a CONCERN)

- [ ] Trailer in `store/` or `art/marketing/`.
- [ ] App size within the GDD target; cold start time measured.
- [ ] Final gf-retro for the game; SESSION_HANDOFF.md short and current.
