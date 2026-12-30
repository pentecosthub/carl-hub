# Carl Hub

Personal Android fork of [ImranR98/Obtainium](https://github.com/ImranR98/Obtainium) (GPL-3.0) rebranded as **Carl Hub** (`app.carlhub.updater`), built for `arm64-v8a` Android devices.

## Key Details

- **App Name:** Carl Hub
- **Package ID:** `app.carlhub.updater`
- **Repository:** `https://github.com/pentecosthub/carl-hub`
- **Platform:** Android `arm64-v8a` APK (`CarlHub-<version>-android-arm64.apk`)
- **Default Theme:** Dark mode + Crimson Red (`#C8232C`)

## Tracked Apps

Import all 5 via **Import/Export → Import from URL list** (or copy from `branding/carlhub/carl-apps-urls.txt`):

- `https://github.com/pentecosthub/carl-hub` (Self-updates — also auto-added on first run)
- `https://github.com/pentecosthub/carl-cut` (Public)
- `https://github.com/pentecosthub/carlcode` (Private — requires GitHub PAT in Obtainium settings)
- `https://github.com/pentecosthub/carl-ping` (Private — requires GitHub PAT in Obtainium settings)
- `https://github.com/pentecosthub/carl-cars` (Private — requires GitHub PAT in Obtainium settings)

## Conflict-Free Upstream Sync & Releases

- `.github/workflows/carlhub-sync-release.yml` runs daily at **08:00 UTC** and on manual `workflow_dispatch` (`source: latest-release | main`, `force_build: boolean`).
- Upstream tags are fetched into isolated `refs/upstream-tags/*` to prevent tag collisions.
- `branding/carlhub/`, `scripts/rebrand-carlhub.py`, `.github/workflows/`, and `HANDOFF.md` are always preserved across upstream merges, and `scripts/rebrand-carlhub.py` is re-run before every build.

## Persistent Signing Key (In-Place Updates)

Without signing secrets, CI falls back to an ephemeral keystore per run (which requires uninstalling before installing a new release). To enable seamless in-place updates:

1. Generate or reuse your Android release keystore (`.jks` / `.p12`).
2. Base64-encode it: `base64 -w0 carlhub-release.jks` (Linux/macOS) or `[Convert]::ToBase64String([IO.File]::ReadAllBytes("carlhub-release.jks"))` (PowerShell).
3. Add GitHub Actions Repository Secrets in `pentecosthub/carl-hub`:
   - `ANDROID_KEYSTORE` (base64 keystore)
   - `ANDROID_KEYSTORE_PASSWORD` (keystore password)
   - Optional: `ANDROID_KEY_ALIAS` and `ANDROID_KEY_PASSWORD` (auto-detected / defaults to `ANDROID_KEYSTORE_PASSWORD` if omitted)
