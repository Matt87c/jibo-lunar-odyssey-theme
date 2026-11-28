# Physical-device release acceptance

**v1.1.3 acceptance:** Matt87c confirmed on November 28, 2026 that he tested the v1.1.3 install ZIP on his Jibo and approved it for stable release. The installed `jibo-tbd` version and individual check results were not reported.

ZIP SHA-256: `12af2fa0be5dff1737ba8fb3541a0857f8ea573685b623df584f2f6c9cd6a2be`

## Checklist for recording individual results

- [ ] Upload ZIP in BEacon and explicitly Apply; no errors, crashes, unusual latency, or unexpected restarts.
- [ ] Idle moon is centered, circular and visually clear; gaze movement does not clip the moon.
- [ ] Say Hey Jibo; cyan listening rim appears, native listening ends, moon returns.
- [ ] Natural blink, double blink, petting, sleep/wake and speaking keep appropriate eye geometry.
- [ ] Ask for a fun fact at least three times; observe entire excitement transitions, laugh, squint and thinking poses; record any undesired stock eye frames.
- [ ] Open main menu, swipe both ways, check all available labels and icons for readability and overlap, tap each visible action and confirm correct skill launches.
- [ ] Exercise Fun Stuff and Personal Report submenus; verify back navigation and confirmation/cancel controls remain distinguishable; check settings and custom skill menus for regressions.
- [ ] Verify custom skills including Talk to NOVA and Agent Mode remain functional and restore the theme on exit.
- [ ] Restart Jibo normally; theme remains active; voice and robot motion function normally.
- [ ] Apply None and verify stock eye, menu art and animations return; reapply Lunar Odyssey.
- [ ] Verify no meaningful rendering slowdown or asset-loading errors during sustained use.

Result: PASS / FAIL / INCOMPLETE __________

Any unexpected stock texture, unreadable label, incorrect action or persistence issue must be documented. Test on 3.1.8 and 3.2.1 before asserting verified support for both versions; if only one device/version is available, report the actual tested version and leave other versions unverified. Keep the old working theme available for rollback. No firmware change is necessary.
