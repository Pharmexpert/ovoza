# Ovoza 10.0 — build jarayoni (15.10.2026)

## Buyruqlar
```
python3 ext/build.py                                  # UI: ext/index.base.html + ext*.js|css → assets/index.html
VARIANT=test bash build_all.sh 10.0-test1 121         # sinov APK (uz.ovoza.test, «Ovoza Test»), 2 ABI
ABIS=arm64-v8a VARIANT=test bash build_all.sh 10.0-test1 121   # faqat 64-bit (kichik sinov APK, ≈ −36 MB)
bash build_all.sh 10.0 122 && bash build_aab.sh 10.0 122       # Play uchun: avval release APK (build/ tayyorlanadi), soʻng AAB
LITE=1 ...                                            # modelsiz (uz_*.onnx siz) APK
```
Chiqish: `/mnt/user-data/outputs/Ovoza[-Test]-<ver>.apk`, `Ovoza-<ver>.aab`, **`Ovoza[-Test]-<ver>-mapping.txt`** (R8 xaritasi — Play Console → App bundle explorer → «Upload ReTrace mapping file»).

Muhit: SDK /home/claude/sdk (platforms;android-36, build-tools;36.0.0 — `d8.jar` ichida R8 ham bor), bundletool /home/claude/dl/bundletool.jar, kalit keys/ovozxat.jks (keys/pass.txt), Java 21 (`-source/-target 17`).

## Qadamlar (build_all.sh)
1. **Manifest** — versiya; test variantida paket `uz.ovoza.test`, authority/REMIND nomlari almashtiriladi.
2. **Kutubxonalar** — `libs/{play,ocr,cred,webkit}/*.aar|*.jar`:
   - Dedupe: fayl nomi `artefakt-<versiya>.(aar|jar)` boʻyicha guruhlanadi (`-jvm` qoʻshimchasi tashlanadi: annotation-jvm ≡ annotation, collection-jvm ≡ collection), `sort -V` bilan **eng yuqori versiya** olinadi. Roʻyxat: `build/libs_all.txt` → `build/libs_sel.txt` (97 → 64).
   - AAR: `classes.jar` (javac/R8 ga), `res/` (aapt2 compile), `R.txt` bor boʻlsa `--extra-packages`, `jni/<abi>/*.so` (ABIS ga mos), `proguard.txt` (R8 ga).
   - JAR: faqat `.class` bori; ichidagi `META-INF/proguard/*.pro` R8 ga qoʻshiladi.
   - Manifest birlashtirish qoʻlda: `AndroidManifest.xml` da Billing/Play services (8.8 dan), **credentials** (CredentialProviderMetadataHolder, HiddenActivity, IdentityCredentialApiHiddenActivity), **play-services-auth** (SignInHubActivity, RevocationBoundService), `appComponentFactory=androidx.core.app.CoreComponentFactory`. Yangi AAR qoʻshilsa — uning `AndroidManifest.xml` `<application>` qismini koʻchiring va `proguard/ovoza.pro` ga keep qoʻshing.
   - Manbalar: `/home/claude/deps2/build.gradle` (JitPack + google + mavenCentral) → `out/{ocr,cred,webkit}`; Tesseract4Android 4.7.0 (openmp varianti emas), androidx.credentials 1.5.0 + play-services-auth 1.5.0, googleid 1.1.1, webkit 1.12.1.
3. **aapt2** compile/link (`--custom-package uz.ovozxat --extra-packages <AAR paketlari> --auto-add-overlay`).
4. **javac** (`-cp android.jar + vosk/jna/ort/jump3r + AAR classes.jar`).
5. **R8** (test va release bir xil): `com.android.tools.r8.R8 --release --min-api 26 --lib android.jar --pg-conf proguard/ovoza.pro [--pg-conf proguard/test.pro] <AAR proguard.txt lar> --pg-map-output build/mapping.txt --output build/apk build/app.jar <kutubxona jarlari>`. Log: `build/r8.log`. Natija: 1 ta classes.dex (≈4,7 MB; D8 bilan ≈7 MB edi).
   - `proguard/ovoza.pro`: `uz.ovozxat.**` toʻliq, `@JavascriptInterface` metodlar, Vosk/JNA, ONNX Runtime, Tesseract/Leptonica (JNI), jump3r, Billing, gms, credentials/googleid, webkit, manifestdagi komponentlar (Activity/Service/Receiver/Provider merosxoʻrlari, CoreComponentFactory, datatransport), Kotlin metadata; `-dontwarn` + `-ignorewarnings`.
   - `proguard/test.pro`: SourceFile/LineNumberTable (stack trace oʻqiladigan boʻlsin).
6. **Assets** nusxalanadi (LITE=1 → *.onnx olib tashlanadi).
7. **Native .so** — har ABI (`ABIS`, odatiy `arm64-v8a armeabi-v7a`): vosk, jna, ort (`/home/claude/<n>/jni/<abi>`) + AAR jni (tesseract, leptonica, jpeg, pngx). `extractNativeLibs="false"` → `.so` va `.onnx` **siqilmasdan** (`zip -n .onnx:.so`) joylanadi, `zipalign -P 16 4` (16 KB sahifa).
8. **apksigner** (v1+v2+v3), `zipalign -c -P 16`, `aapt2 dump badging` (native-code ikkala ABI).

build_aab.sh: `aapt2 link --proto-format` → `build/aab/mod/{manifest,dex,res,assets,lib/<abi>}` → bundletool `build-bundle` (config: ABI split yoqiq, til/zichlik split oʻchiq, `uncompressNativeLibraries`, `assets/*.onnx` siqilmaydi) → jarsigner → tekshiruv uchun universal APK. Play har qurilmaga faqat oʻz ABI sini beradi.

## Hajmlar (10.0-pre, test, 2 ABI)
| Qism | Hajm |
|---|---|
| Universal APK (2 ABI) | **≈157 MB** (8.9: ≈100 MB, 1 ABI) |
| arm64-v8a .so | 47,9 MB (onnxruntime 33, vosk 10, tesseract 3,8, leptonica 2,6, jna 0,2) |
| armeabi-v7a .so | 36,0 MB |
| assets (uz_text + uz_dec_hq) | 57,8 MB (siqilmagan) |
| classes.dex (R8) | 4,7 MB |
| res (appcompat/core/credentials) | ≈480 fayl |
| AAB | ≈100 MB; Play dan yuklanadigan APK (1 ABI) ≈ 110–120 MB oʻrnatilgan |

Kichikroq sinov APK kerak boʻlsa: `ABIS=arm64-v8a` (−36 MB) yoki `LITE=1` (−58 MB).

## Xavfsizlik (1-faza)
- `Pro.APIS = {"https://ovoza.cloud/api"}` — DF domeni olib tashlandi.
- `res/xml/backup_rules.xml`, `data_extraction_rules.xml`: `pro.xml` (qurilma ID, obuna, kod ruxsatnomasi) va `ai.xml` (API kaliti) zaxiradan chiqarildi.
- **SHA-256**: `Models.java` — nllb_enc/nllb_dec/mms_uz (HF LFS ETag = SHA-256 dan olingan; birinchi toʻliq yuklashda yana bir bor tasdiqlang) va uz_text/uz_dec_hq (`sha256sum assets/*.onnx`). Server `GET https://ovoza.cloud/api/models.json` → `{name:{url,sha256,size}}` ustunlik qiladi (`models` prefs da keshlanadi); `sha256:null` → tekshirilmaydi. Tekshiruv joylari: `MainActivity.downloadMt` (fetch dan keyin `Models.check`), `UzTts.download`, `RC_UZIMP` (fayldan oʻrnatish). Mos kelmasa fayl oʻchiriladi, «fail» qaytadi.
- **WebView**: `androidx.webkit.WebViewAssetLoader` → sahifa `https://appassets.androidplatform.net/assets/index.html`; `setAllowFileAccess(false)`, file/universal access oʻchiq; `shouldInterceptRequest` index.html ga `Content-Security-Policy` (MainActivity.CSP) va `X-Content-Type-Options` qoʻyadi, mime (js/css/json/ttf…) toʻgʻrilanadi; `shouldOverrideUrlLoading` faqat shu originni ichkarida qoldiradi. Nisbiy yoʻllar (`pdf/pdf.worker.min.js`, `js/*.js`, `Golos.ttf`) oʻzgarmaydi.
  - **localStorage koʻchirish**: eski versiya file:// origin'da edi. Birinchi ishga tushirishda (`app.lsMigrated` yoʻq) `loadDataWithBaseURL("file:///android_asset/…")` bilan boʻsh sahifa localStorage'ni `Native.lsMigrate(json)` ga beradi → yangi origin ochiladi → `onPageFinished` da qiymatlar `localStorage.setItem` bilan tiklanadi → sahifa qayta yuklanadi (bir marta). 5 s javob boʻlmasa baribir yangi origin ochiladi.
  - WebView debugging faqat `uz.ovoza.test` da (`isTestBuild()`).
- `extractNativeLibs="false"`, `allowBackup` qoladi.

## Yangi Java fayllar
`Models.java`, `Ocr.java`, `WebScreen.java`, `GoogleAuth.java`, `Convert.java`; MainActivity: Bridge «10.0 koʻpriklari» bloki, `handleBack` (WebScreen avval), `api` whitelist + `convert|models.json`.

## Muammolar / eslatmalar
- R8 `build/r8.log` da «Proguard configuration rule does not match anything» koʻp — zararsiz (AAR qoidalari).
- jump3r (LGPL) — Play eʼlonida litsenziya koʻrsatiladi (docs/LITSENZIYA.md).
- Google sign-in uchun `googleClient(id)` → Android **Web client ID** (serverClientId) kerak (`/api/config.googleClientId`); Play Console SHA-256 (keys/ovozxat.jks: `5ac31e7c…b9c1`) Google Cloud'da Android OAuth client sifatida roʻyxatdan oʻtgan boʻlishi shart.
- OCR til fayllari server `GET /api/ocr/<lang>.traineddata` dan (server-agent), zaxira GitHub tessdata_fast.
