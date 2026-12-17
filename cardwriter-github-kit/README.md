# CardWriter APK decompile / patch / rebuild kit

This repository starts from the uploaded `app-debug.apk`. It does **not** contain the original Android Studio source project.

## What this GitHub Action does

1. Uses Apktool to decode the APK into Smali/resources.
2. Searches the decoded Smali for the currently embedded MIFARE key bytes.
3. If you configure the OLD Key A and OLD Key B as GitHub Actions repository variables, it replaces those exact byte sequences with the requested keys.
4. Rebuilds and signs an APK, then publishes it as a downloadable Actions artifact.

## Requested replacement keys

- Key A: `5A4544444947` (6 bytes)
- Key B: `4954414C3031` (6 bytes)

## Upload to GitHub

1. Create a **private** GitHub repository.
2. Upload all files in this ZIP, including `app-debug.apk` and `.github/workflows/rebuild-apk.yml`.
3. Open **Settings → Secrets and variables → Actions → Variables**.
4. Add these variables after the scan report identifies the old values:
   - `OLD_KEY_A_HEX` — existing Key A in the APK, 12 hex characters.
   - `OLD_KEY_B_HEX` — existing Key B in the APK, 12 hex characters.
5. Open **Actions → Decompile, patch and rebuild APK → Run workflow**.
6. Download the `cardwriter-apk` artifact from the completed run.

## Important limitations

- The old key values are not known from the supplied information. The workflow will first produce a `smali-key-scan` artifact/report. Review it and identify the exact old Key A and Key B before setting the variables and rerunning.
- This patcher replaces byte sequences in Smali only. If the app constructs keys dynamically, stores them encrypted, or obtains them from native code, this automatic patch will not modify that implementation. The scan report must be reviewed before treating the APK as updated.
- Re-signing changes the APK signing certificate. Android generally will not install it as an in-place update over the original app signed with a different certificate; uninstalling the old app may be required and can erase app data.
- An API secret embedded in an APK is extractable. Do not put production server secrets in a client APK. The MIFARE Key A/B are card-sector authentication keys, not API keys.
- Keep this repository private because it contains your APK and card authentication keys.
