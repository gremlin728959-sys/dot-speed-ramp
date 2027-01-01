# Validation / Проверка

Version: 1.0.0. Native host: DaVinci Resolve Studio 21.1.1.10 on macOS.

## Reproducible offline checks
- 3,630 grouped mathematical checks for range, bounded speed, monotonicity, unity endpoint slopes, zero-strength identity and smooth step blend.
- 5,040 serialized expression comparison cases across six profiles and four durations, two timeline origins and three strengths.
- Deterministic generated templates compared byte-for-byte to verified installed templates.
- Tampered-copy negative check must fail validation.
- No network, external package, paid service or live Resolve process is needed for these offline checks. Historic native receipts are evidence, not a fresh native run.

## Actual Resolve validation
- Six original templates applied using the official Resolve SDK AddTransition API on six separate test timelines at 60 fps (32-frame transitions).
- All six complete 240-frame exports: decoded framemd5 matches independent original direct-node render exactly.
- Glide 20, 40 and 48 frames: actual exports. 40 and 48 exact frame hashes, 20 identical decoded source markers and branches, min H.264 image SSIM 0.999194.
- Snap 20 and Hero 32 additionally validated on a 30 fps timeline with 60 fps source footage.
- 276 non-blended decoded markers across all 11 trials match expected source ID and branch exactly.
- All outputs decoded fully and are silent. No source clip range change or audio track change in test timelines.
- Both isolated QA projects reopened. One interrupted empty test timeline from the crash was skipped, not represented as a successful test.
- All six preset names observed in graphical Effects Library; Snap physically dragged onto a test cut. Native Inspector controls Strength, Blend center and Blend width confirmed. Actual duration change 90 to 32 frames; 240 timeline frames unchanged. All 32 host expressions checked.
- The independent direct-node Glide trial also checked both branch identities at Strength=0 (64 decoded source markers), true repeat/skip at Strength=1, and unit progression at the endpoints.

## Caveat
During the long sequence a Resolve process (uptime 27 hours) exited with SIG11 in Fusion LuaJIT/AutoParameter. The cause was not established. The exact isolated Hero trial was reconstructed after normal restart because the unsaved timeline was incomplete. A single re-run succeeded; all remaining final trials completed. No long-run stability guarantee is made.

These tests used synthetic media only. Native host crash correlation is not proof of cause. Actual Windows verification is listed separately if performed. The installed templates contain original Fusion expression graphs only; no third-party preset data or user project is included.

## Evidence files
- pack-native-qa.json: 11 exact preset hashes, native expression checks, timeline ranges and completed job metadata.
- pack-export-verification.json: full decoding / frame comparisons.
- pack-source-marker-qa.json: 276 decoded source ID and branch checks.
- ui-drag-drop-qa.json: native GUI application/resize and SDK readback.

No raw diagnostic media or user paths are required to read these reports.

Windows preflight was read-only. No Windows Resolve render or preset install was performed; the target machine was occupied and the standard Resolve executable/SDK locations were unavailable. This is not a statement that Resolve cannot run on Windows.
