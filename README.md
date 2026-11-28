# Lunar Odyssey for Jibo

**Developer: [matt87c](https://github.com/Matt87c).** A detailed full-moon eye with a subtle starfield, cyan listening rim, lunar expressions and 24 coordinated space-console menu icons for BEam / BEacon. No executable content or firmware modifications are included in the installable ZIP.

![Lunar Odyssey banner](banner.png)

## Install

1. Confirm your installed `jibo-tbd` version is **3.1.8 or newer**. Back up your current working theme and retain its install ZIP.
2. In BEacon, open **Store → Themes → ⋯ → Upload ZIP**. Select the built `jibo-lunar-odyssey-theme.zip` from the release assets or `dist/`.
3. Select **Lunar Odyssey → Apply**. Upload alone does not activate a theme.
4. To restore the original appearance, apply **None** or your previous theme.

Do not upload the source archive; it contains build scripts that the theme installer rejects. No credentials, network services, scripts, or modifications to Jibo are required by the installable ZIP.

## Appearance and compatibility

- Full-moon eye, bright silver-gray cratered terrain, 125% stock eye scale, dark starfield.
- Listening has a distinct cyan-blue lunar rim; the dimmer closed-eye image is deformed by native eye motion.
- 24 original PNG icons cover the 22 exact main-menu, Fun Stuff, and Personal Report icon filenames confirmed in BEam v3.1.8 and v3.2.1, plus Bad Apple and Back where those filenames are requested.
- Dark spacecraft-console button art, native labels and paging. Existing actions are unchanged. Themed button artwork does not adopt native button colors; test confirmation/cancel and other shared menus for visual clarity. Nonstandard skill interfaces and unmatched icons remain stock; this is not a universal reskin.
- Six optional animation texture overrides target existing stock filenames; remaining special animations and skill-specific eye textures can still use stock artwork. Native speaking/thinking behavior is not replaced by an independent texture.

**Compatibility status:** candidate. The package is designed against the documented theme schema and inspected asset filenames for v3.1.8 and v3.2.1. Static checks are not physical Jibo acceptance. Complete `docs/HARDWARE_TEST.md` on the exact ZIP before publishing a stable release. The upstream validator is also exercised by the repository CI, once connected to GitHub.

## Build and validate

Python 3.13; artwork generation requires the pinned dependencies and Cairo (on Linux install `libcairo2`). Generated PNGs are committed so a release can be built without regenerating art.

```bash
python -m pip install -r requirements.txt
# Optional: rebuild the preview from its bundled image.
python scripts/update_moon.py --image artwork/moon-preview.png --source preview
# To make the NASA-source candidate, download the original JPEG from
# https://science.nasa.gov/resource/lunar-near-side/ and use:
# python scripts/update_moon.py --image /path/to/lro_nearside.jpg --source nasa-lro
python scripts/build_release.py
python scripts/validate_release.py
```

The install ZIP is reproducible from the same committed assets and build environment. Its SHA-256 is in `dist/SHA256SUMS.txt`. The source archive and install ZIP are different artifacts. Preview images in `preview/` are illustrative mockups, not robot screenshots. See `docs/COMPATIBILITY.md` for exact upstream sources and `docs/HARDWARE_TEST.md` for release criteria.

## Distribution

Intended independent repository: `Matt87c/jibo-lunar-odyssey-theme`. BEacon GitHub store discovery requires a stable published release; attach the built install ZIP (not the GitHub source ZIP). Do not publish the AI preview as a stable scientifically accurate release. The release workflow reruns all validation against the checked-in install ZIP and requires explicit confirmation of hardware acceptance for its exact package hash. Store listing approval is separate from release publication.

## Art and licensing

<!-- MOON_SOURCE_START -->
**Moon source:** AI-generated bright full-Moon illustration, not NASA photography. Its lunar geography is not scientifically verified.

**Release status:** v1.1.3 User-approved bright Moon artwork; physical Jibo acceptance pending.
<!-- MOON_SOURCE_END -->

The starfield, icon glyphs and menu artwork are original procedural illustrations; no stock Jibo art is redistributed. The legacy procedural generator is retained as `scripts/generate_original_art.py` for historical reference; do not run it for the photographic theme. Source and artwork are supplied for review; the maintainer should select a redistribution license before public publication. No official Jibo or 5x1 affiliation is implied.
