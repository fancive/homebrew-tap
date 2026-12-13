# fancive/homebrew-tap

Homebrew tap for [Panelet](https://github.com/fancive/panelet) and [Disk Map](https://github.com/fancive/disk-map).

## Install

```bash
# Panelet · macOS 15+
brew trust --cask fancive/tap/panelet
brew install --cask fancive/tap/panelet

# Disk Map
brew install --cask fancive/tap/disk-map

# Standalone CLI
brew install --formula fancive/tap/disk-map
```

## Release from the signing Mac

Use a clean, reviewed `main` checkout of this tap beside `Panelet` and `disk-map`. Push the new version first. For Disk Map, wait for CI to pass. Keep the Developer ID private key and the notarytool profile in the macOS Keychain. Requires Python 3.9+, Xcode Command Line Tools, GitHub CLI with repo access, jq and Ruby.

```sh
export NOTARY_PROFILE="your-local-profile"
python3 scripts/release.py panelet --publish ~/panelet-notes.md
python3 scripts/release.py disk-map --publish ~/disk-map-notes.md
```

Each command releases one app. Omit `--publish` and its notes path to rehearse the full signing and notarization process without changing releases or the tap. With multiple local Developer ID identities, set `SIGNING_IDENTITY` to the desired SHA-1 fingerprint. Override the source directory with `--source`.

Panelet builds a universal app locally. Disk Map dispatches the main-branch Release workflow and verifies the run against the source commit. Use `--run-id ID` to reuse a successful dispatch on that same commit. Use numeric tags for Disk Map because its legacy `v*` workflow can publish unsigned assets.

The script checks the signed archives, publishes a verified draft and updates only the corresponding tap files. It stops on existing tags or concurrent changes. If a push fails after publication, check the published checksums and finish the tap commit from the local checkout. Never replace live assets. Temporary builds and Apple logs are under `~/Library/Caches` in the printed run directory.

Run `python3 -B scripts/test_release.py` for offline release tests. With the CLI installed, `scripts/test-disk-map.sh` runs the Homebrew formula test using the installed CA bundle.
