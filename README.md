# مزاد المعرفة — Knowledge Auction (Android)

An offline-first **Android** two-team Arabic knowledge auction game show application built by **Aziz Tabakh (`tbk0`)**. Teams compete live out loud by bidding on how many verified answers they can name before the timer runs out, managed effortlessly by a host judge.

> **Supported Distribution**: This project is distributed exclusively as an **Android application** (`com.knowledgeauction.app`). Standalone web hosting and PWA distribution have been removed, while the shared TypeScript game engine and React interface remain bundled directly inside the Android APK.

## Screenshots

| Main Menu | Category Board | Live Auction | Recovery & Countdown | Question Bank |
|---|---|---|---|---|
| ![Main Menu](docs/screenshots/home.png) | ![Category Board](docs/screenshots/board.png) | ![Auction](docs/screenshots/auction.png) | ![Answering Recovery](docs/screenshots/answering_recovered.png) | ![Question Bank](docs/screenshots/question_bank.png) |

## Main Features

- **Two-Team Auction Gameplay & Quick Presets**: Remembers team names and favorite category presets (`Classic Mix`, `Cars Pack`, `Sports Pack`, `Random 8`), configurable answer timer (`30s`, `45s`, `60s`), min bid, and increment.
- **Host Judge Mode & Lifecycle Safety**: Built for live two-team play out loud with a `+1` spoken tally, collapsible approved-answer list, one-tap win/fail verdict buttons, pause/resume clock freeze (including on Android app switch), screen wake-lock (`FLAG_KEEP_SCREEN_ON`), and audio/vibration cues.
- **61 Extensible Categories**: 50 core general knowledge categories plus 11 dedicated automotive and motorsport categories (Car Brands, Car Models, Supercars & Hypercars, Classic Cars, Electric Vehicles, Automotive Technology, Motorsports, Formula 1 Teams & Drivers, Motorcycle Brands & Models, Automotive History, Engines & Mechanical Components).
- **4,367 Globally Balanced, Factually Verified Questions**: Every category holds at least `15` verified questions (`5` Easy / `5` Medium / `5` Hard minimum). Questions follow the Arabic `"كم تقدر تذكر ...؟"` format, carry source references, have at least 8 verified distinct answers (average 40.12 answers/question), and maintain worldwide regional representation (`19.94%` Africa, `20.02%` Asia, `20.08%` Europe, `11.93%` North America, `11.99%` South America, `10.0%` Middle East & Arab World, `6.04%` Oceania; `0` concentration flags).
- **Unlimited Question Changes & Non-Repetition**: Unlimited question changes before the auction closes; displayed and replaced questions never repeat within the same match.
- **Improved Arabic Answer Validation**: Normalizes Arabic diacritics, alef (`أإآٱ`), teh marbuta (`ة/ه`), alef maksura (`ى/ي`), definite article (`ال`), Arabic-Indic digits, and English aliases; prevents false fuzzy matches on numeric variants; rejects generic/partial guesses; and preserves a host manual-correction audit trail.
- **Automatic Opponent Scoring**: If the winning bidder fails to reach the bid count before the timer expires, the opposing team automatically receives the full round points.
- **100% Offline Android SQLite Persistence & DB Migration**: Runs completely offline with zero network permissions required; all 61 categories, 4,367 questions, active match autosaves, and match history live in native `SQLiteDatabase` (`PRAGMA user_version = 4` upgrades bundled banks while preserving `games` history, custom categories, usage counts, and host-added questions).

## Android Installation

1. Download `KnowledgeAuction-v2.1.0-release.apk` and `KnowledgeAuction-v2.1.0-release.apk.sha256` from the **GitHub Releases** page.
2. Verify the SHA-256 checksum (optional):
   ```powershell
   Get-FileHash KnowledgeAuction-v2.1.0-release.apk -Algorithm SHA256
   ```
3. Install on an Android 7.0+ (API 24+) device via file manager or ADB:
   ```powershell
   adb install -r KnowledgeAuction-v2.1.0-release.apk
   ```

## Technology Stack

- **Android Shell**: Kotlin, Jetpack Compose (`ComponentActivity` + edge-to-edge `WebView`), Android `SQLiteDatabase` (`@JavascriptInterface` bridge)
- **Bundled UI & Shared Engine**: React 19, TypeScript, Tailwind CSS v4, Vite 7, Lucide Icons
- **Question Audit & Verification Pipeline**: Python 3 querying REST Countries / ISO 3166, Nobel Foundation Official API, US DOT NHTSA vPIC Vehicle Registry, Jolpica / Ergast F1 Archive, IUPAC Periodic Table, NASA/IAU Solar System, UNESCO World Heritage, FIFA/UEFA records, and Wikipedia-sitelink cross-verified Wikidata
- **Automated Testing**: Vitest

## Question Bank Audit & Quality

Every question in `data/question_bank.json` has been audited and assigned an explicit `verificationStatus` (`VERIFIED`, `NEEDS REVIEW`, or `REJECTED`), `verifiedAt`, and `sources[]`:

- Baseline 25,000 raw generated questions audited: `17,620` rejected (artificial letter/length filler and awkward taxonomy artifacts), `7,348` held for cross-verification, `32` initially verified.
- After cross-verification against institutional APIs, region-stratified Wikidata, and global Wikipedia sitelinks plus automotive/motorsport expansion and worldwide geographic rebalancing: **`4,367 VERIFIED`** active questions across **`61`** categories (`1,458` Easy, `1,451` Medium, `1,458` Hard; minimum `15` per category; `0` missing sources; minimum `8` verified answers/question; `0` regional concentration flags).
- Full per-category breakdown, geographic balance, and shortfalls below 1,000 are recorded transparently in [`data/question_quality_report.json`](data/question_quality_report.json) and [`data/geo_distribution_report.json`](data/geo_distribution_report.json).

## Build From Source (Android)

1. Install Node dependencies and bundle the shared React UI into Android assets:
   ```powershell
   npm install
   npm run build:mobile
   ```
2. Run the automated test suite:
   ```powershell
   npm test
   ```
3. Build the Android Release APK (set `KA_KEYSTORE_PATH`, `KA_KEYSTORE_PASSWORD`, `KA_KEY_ALIAS`, `KA_KEY_PASSWORD` or `android-app/keystore.properties` outside Git for production signing; falls back to local debug signing if absent):
   ```powershell
   cd android-app
   .\gradlew.bat assembleRelease
   ```
   Output APK: `android-app/app/build/outputs/apk/release/app-release.apk`

## Copyright & License

Copyright © 2026 **Aziz Tabakh (`tbk0`)**.

Released under the **MIT License** — see [LICENSE](LICENSE).
