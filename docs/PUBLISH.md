# Publish Lunar Odyssey v1.1.3

Developer: `matt87c`. Intended public repository: https://github.com/Matt87c/jibo-lunar-odyssey-theme

The approved bright Moon is an artistic AI-generated illustration, not NASA photography. The 24 space-themed icons are unchanged. The exact v1.1.3 install archive is retained; the release workflow now accepts the approved artistic Moon and still requires physical-device acceptance. Do not claim scientific or hardware verification that has not occurred.

## 1. Publish the source

Before publicly distributing, confirm your choice of redistribution license and rights to the included artwork. Install Git and GitHub CLI, then authenticate as `Matt87c`:

```bash
gh auth login
gh auth status
```

Extract this source ZIP, open its `jibo-lunar-odyssey-theme` directory, and run these commands **if the intended repository does not already exist**:

```bash
git init -b main
git add .
git commit -m "Prepare Lunar Odyssey v1.1.3 by matt87c"
gh repo create Matt87c/jibo-lunar-odyssey-theme --public --source=. --remote=origin --push
```

If the repository already exists, do not overwrite it. Clone it, compare the existing content, and merge the updated source into the existing history instead.

## 2. Verify hardware and CI

Run the validation workflow on GitHub and check the result. Complete `docs/HARDWARE_TEST.md` using `dist/jibo-lunar-odyssey-theme.zip`; explicitly record the actual installed Jibo version, results and checksum. Never confirm hardware acceptance unless the test passed.

Exact tested ZIP SHA-256:

```
12af2fa0be5dff1737ba8fb3541a0857f8ea573685b623df584f2f6c9cd6a2be
```

## 3. Publish stable release

After hardware acceptance and successful CI, open Actions > Publish hardware-accepted theme > Run workflow on main. Enter the exact checksum above and confirm `hardware_passed`. Alternatively, run:

```bash
gh workflow run release.yml --repo Matt87c/jibo-lunar-odyssey-theme --ref main -f tested_sha256=12af2fa0be5dff1737ba8fb3541a0857f8ea573685b623df584f2f6c9cd6a2be -f hardware_passed=true
```

The workflow verifies the package, source provenance, exact tested hash and upstream validators before publishing `v1.1.3` with the install ZIP named `jibo-lunar-odyssey-theme.zip` and `SHA256SUMS.txt`. Check the workflow's final status and release assets at:

https://github.com/Matt87c/jibo-lunar-odyssey-theme/releases/tag/v1.1.3

GitHub publication and BEacon storefront inclusion are separate. Supply the repository URL (not the source ZIP) for storefront listing once the stable release is confirmed.

No remote repository or release was created by the authoring environment.
