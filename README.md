# مزاد المعرفة (Knowledge Auction Android)

Run a live two-team Arabic knowledge auction game 100% offline on Android. Teams bid on how many verified answers they can shout out before the clock stops, while a host judge calls the round in one tap.

Built by **Aziz Tabakh (`tbk`)**. This repository distributes the **Android app** (`com.knowledgeauction.app`) exclusively and bundles the React UI and TypeScript game engine inside the APK.

## Android Installation

1. Download `KnowledgeAuction-v2.1.1-release.apk` and `KnowledgeAuction-v2.1.1-release.apk.sha256` from **GitHub Releases**.
2. Verify the checksum in PowerShell (optional):
   ```powershell
   Get-FileHash KnowledgeAuction-v2.1.1-release.apk -Algorithm SHA256
   ```
3. Install on Android 7.0+ (API 24+) via file manager or ADB:
   ```powershell
   adb install -r KnowledgeAuction-v2.1.1-release.apk
   ```

## Screenshots

| Main Menu | Category Board | Live Auction | Recovery & Countdown | Question Bank |
|---|---|---|---|---|
| ![Main Menu](docs/screenshots/home.png) | ![Category Board](docs/screenshots/board.png) | ![Auction](docs/screenshots/auction.png) | ![Answering Recovery](docs/screenshots/answering_recovered.png) | ![Question Bank](docs/screenshots/question_bank.png) |

## Main Features

- **Host Judge Mode (No Typing Needed)**: Tap `+1` for spoken answers, check a collapsible approved-answers list, and tap Win or Fail directly without typing on a phone keyboard.
- **Fast Match Setup**: Remember team names locally and load categories in one tap with presets (`Classic Mix`, `Cars Pack`, `Sports Pack`, `Random 8`), `30s`/`45s`/`60s` timers, and custom bid rules.
- **4,367 Globally Balanced Questions (`61` Categories)**: Play `50` general topics plus `11` automotive and motorsport categories. Every category holds at least `15` verified questions (`5` Easy `200`, `5` Medium `400`, `5` Hard `600`) with `8+` distinct answers (avg `40.12`) and `0` regional concentration flags (`19.94%` Africa, `20.02%` Asia, `20.08%` Europe, `11.93%` North America, `11.99%` South America, `10.0%` Middle East & Arab World, `6.04%` Oceania).
- **Auction & Arabic Answer Engine**: Support unlimited pre-bid question changes, zero repeat questions in a match, automatic opponent points on failed bids, and Arabic/English spelling normalization.
- **Offline Android Lifecycle Safety**: Keep the screen awake (`FLAG_KEEP_SCREEN_ON`), auto-pause countdowns when switching apps, trigger audio and vibration cues, and migrate bundled `SQLiteDatabase` data (`PRAGMA user_version = 4`) while keeping saved games and host custom questions.

## Question Bank Quality

Audited all `25,000` raw baseline questions, rejected `17,620` unverified filler rows, and rebuilt **`4,367 VERIFIED`** questions from REST Countries, Nobel Foundation API, NHTSA vPIC, Jolpica F1, IUPAC, NASA/IAU, UNESCO, FIFA/UEFA, and cross-verified Wikipedia/Wikidata sources (`1,458` Easy, `1,451` Medium, `1,458` Hard, `0` missing sources). Inspect full breakdowns in [`data/question_quality_report.json`](data/question_quality_report.json) and [`data/geo_distribution_report.json`](data/geo_distribution_report.json).

## Technology Stack

- **Android App**: Kotlin, Jetpack Compose (`ComponentActivity` + `WebView`), native Android `SQLiteDatabase` (`@JavascriptInterface`)
- **Offline UI & Game Engine**: React 19, TypeScript, Tailwind CSS v4, Vite 7, Lucide Icons
- **Verification Pipeline & Tests**: Python 3 fact/geo audit pipeline and Vitest (`17` automated checks)

## Build From Source

1. Install Node packages and bundle the offline UI into Android assets:
   ```powershell
   npm install
   npm run build:mobile
   ```
2. Run typecheck and Vitest:
   ```powershell
   npx tsc --noEmit
   npm test
   ```
3. Build the release APK inside `android-app/` (supply `keystore.properties` or `KA_KEYSTORE_*` env vars outside Git for release signing; debug signing acts as fallback):
   ```powershell
   cd android-app
   .\gradlew.bat assembleRelease
   ```
   APK path: `android-app/app/build/outputs/apk/release/app-release.apk`

## Copyright & License

Copyright (c) 2026 **Aziz Tabakh (`tbk`)**.

Licensed under the **MIT License**. See [LICENSE](LICENSE).
