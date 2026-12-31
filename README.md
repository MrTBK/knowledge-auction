# مزاد المعرفة — Knowledge Auction (Android)

An offline-first **Android** two-team Arabic knowledge auction game show application. Teams compete by bidding on how many verified answers they can name before the timer runs out.

> **Supported Distribution**: This project is distributed exclusively as an **Android application** (`com.knowledgeauction.app`). Standalone web hosting and PWA distribution have been removed, while the shared TypeScript game engine and React interface remain bundled directly inside the Android APK.

## Screenshots

| Main Menu | Category Board | Live Auction | Recovery & Countdown | Question Bank |
|---|---|---|---|---|
| ![Main Menu](docs/screenshots/home.png) | ![Category Board](docs/screenshots/board.png) | ![Auction](docs/screenshots/auction.png) | ![Answering Recovery](docs/screenshots/answering_recovered.png) | ![Question Bank](docs/screenshots/question_bank.png) |

## Main Features

- **Two-Team Auction Gameplay**: Custom team names, configurable answer timer (`30s`, `45s`, `60s`), configurable minimum starting bid and increment, turn-based bidding, and pass handling.
- **61 Extensible Categories**: 50 core general knowledge categories plus 11 dedicated automotive and motorsport categories (Car Brands, Car Models, Supercars & Hypercars, Classic Cars, Electric Vehicles, Automotive Technology, Motorsports, Formula 1 Teams & Drivers, Motorcycle Brands & Models, Automotive History, Engines & Mechanical Components).
- **6,309 Factually Verified Questions**: Every active question follows the Arabic `"كم تقدر تذكر ...؟"` prompt format, carries explicit source references, has at least 8 verified distinct answers (average 36.4 answers/question), and is balanced across Easy (`200`), Medium (`400`), and Hard (`600`) difficulty levels.
- **Unlimited Question Changes & Non-Repetition**: Unlimited question changes before the auction closes; displayed and replaced questions never repeat within the same match.
- **Improved Arabic Answer Validation**: Normalizes Arabic diacritics, alef (`أإآٱ`), teh marbuta (`ة/ه`), alef maksura (`ى/ي`), definite article (`ال`), Arabic-Indic digits, and English aliases; prevents false fuzzy matches on numeric variants; rejects generic/partial guesses; and preserves a host manual-correction audit trail.
- **Automatic Opponent Scoring**: If the winning bidder fails to reach the bid count before the timer expires, the opposing team automatically receives the full round points.
- **100% Offline Android SQLite Persistence**: All 61 categories, 6,309 questions, active match autosaves, and full match history run offline inside Android's native `SQLiteDatabase`, surviving app restarts and timer interruptions.

## Android Installation

1. Download `KnowledgeAuction-v2.0.0-release.apk` and `KnowledgeAuction-v2.0.0-release.apk.sha256` from the **GitHub Releases** page.
2. Verify the SHA-256 checksum (optional):
   ```powershell
   Get-FileHash KnowledgeAuction-v2.0.0-release.apk -Algorithm SHA256
   ```
3. Install on an Android 7.0+ (API 24+) device via file manager or ADB:
   ```powershell
   adb install -r KnowledgeAuction-v2.0.0-release.apk
   ```

## Technology Stack

- **Android Shell**: Kotlin, Jetpack Compose (`ComponentActivity` + edge-to-edge `WebView`), Android `SQLiteDatabase` (`@JavascriptInterface` bridge)
- **Bundled UI & Shared Engine**: React 19, TypeScript, Tailwind CSS v4, Vite 7, Lucide Icons
- **Question Audit & Verification Pipeline**: Python 3 querying REST Countries / ISO 3166, Nobel Foundation Official API, US DOT NHTSA vPIC Vehicle Registry, Jolpica / Ergast F1 Archive, IUPAC Periodic Table, NASA/IAU Solar System, UNESCO World Heritage, FIFA/UEFA records, and Wikipedia-sitelink cross-verified Wikidata
- **Automated Testing**: Vitest

## Question Bank Audit & Quality

Every question in `data/question_bank.json` has been audited and assigned an explicit `verificationStatus` (`VERIFIED`, `NEEDS REVIEW`, or `REJECTED`), `verifiedAt`, and `sources[]`:

- Baseline 25,000 raw generated questions audited: `17,620` rejected (artificial letter/length filler and awkward taxonomy artifacts), `7,348` held for cross-verification, `32` initially verified.
- After cross-verification against institutional APIs and Wikipedia sitelinks plus automotive/motorsport expansion: **`6,309 VERIFIED`** active questions across **`61`** categories (`2,101` Easy, `2,107` Medium, `2,101` Hard; `0` missing sources; minimum `8` verified answers/question).
- Full per-category breakdown and shortfalls below 500/1000 are recorded transparently in [`data/question_quality_report.json`](data/question_quality_report.json).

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

## License

MIT License — see [LICENSE](LICENSE).
