# Ovoza 10.0 — agentlar uchun umumiy kelishuv (15.10.2026)

Loyiha: /home/claude/app (git master). Android WebView ilova: UI = ext/index.base.html (monolit, 8.4) + ext/ext*.js|css (python3 ext/build.py → assets/index.html). Java: src/uz/ovozxat/*.java (paket uz.ovozxat, app id uz.ovoza). Server: server/ovoza_admin (FastAPI + sqlite), deploy skriptlar server/deploy.
Hujjatlar: HANDOVER.md (tarix), docs/REJA_10.md (reja), docs/CHALA_ISHLAR.md.

## UI kelishuvlari (ext modullari)
- Har modul: `/* ===================== v10.0 · extNN: nomi ===================== */ (function(){ ... })();` — asosiy IIFE ichiga qoʻshiladi, shuning uchun global yordamchilar koʻrinadi:
  `$`(id), `N` (Native koʻprik, `window.Native`), `LS.get/set`, `esc`, `toast(msg,act,fn)`, `scr(id,on)` (section .on), `navTo('hub'|'kt'|'lib'|'main'|'au'|'pf')`, `pickSheet(title,[[k,t,sub]],cur,cb)`, `t18(s)` (uz→ru/en), `i18Tree(el)`, `uiLang`, `setUiLang(k)`, `prof` (profil obyekti, `pfRender`), `HUB` (bosh menyu plitkalari massivi: [icon,name,fn,subFn]), `hubRender`, `todayPlan`, `goalPlan`, `LV=['A1'..'C2']`, `plStart()` (ingliz daraja testi; natija `LS.get('placement')={level}`), `stSc.lv`, `streak()`, `dayS()`, `xpTotal()`, `svg(name)`, `IC` (ikonkalar), `vib(ms)`, `App2.back` zanjiri (orqaga: `const _b=App2.back;App2.back=function(){...return true}`), `App` (Java → JS callbacklar: `App.onApi(id,json)`, `App.onOpen`...), `window.__o34` (kutubxona: BOOKS(), ktOpen, R (oʻquvchi holati), applyRd, rdBar…), `window.__o37` (qaydlar), `window.__o39` (qoʻlyozma), `window.__o47`, `window.__o49` (api) — mavjud boʻlsa.
- Server API: `api(path, body)` — ext49 dagi kabi `N.api(id,path,json)` + `App.onApi`. **ext49 `window.__o49={api,dev,ch,ver,acct}` eksport qiladi** (muvofiqlashtiruvchi qoʻshadi) — yangi modullar `window.__o49.api('/profile',{...})` ishlatadi. Java whitelist regex kengaytiriladi: `/(ping|support|update|auth/[a-z/]+|profile|sources|packs|pack/[A-Za-z0-9_-]+|config|stats|convert)(\?...)?`.
- Tarjima: modul oxirida `const TR={'Oʻzbekcha matn':['Русский','English'],...}; try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}`. Matnlar oʻzbek lotin (ʻ = U+02BB, ʼ = U+02BC). Dinamik matnni `T()` bilan oʻrang: `const T=s=>{try{return t18(s)}catch(e){return s}}`.
- Yangi ekran: `<section id="xx" class="screen">` ni `document.body.appendChild` bilan yarating (scr('xx') ochadi). Varaqlar (bottom sheet) uchun ext22 `askSheet`/`pickSheet` uslubi (.pksh/.pkb).
- Tegish maydoni ≥44px, aria-label, kontrast WCAG AA; qorongʻi mavzu `:root[data-theme="dark"]`.
- Test: `python3 ext/build.py && python3 qa/<test>.py` (Playwright Chromium, mock Native: qa/mock_native.js, qa/mock_lib.js; qa/tlib.py namuna). `bash qa/run_all.sh` toʻliq regressiya.
- `index.base.html` va `patches.py` ga TEGMANG — kerak boʻlsa, hisobotda «muvofiqlashtiruvchi uchun» deb yozing.

## Java koʻprik nomlari (10.0, Java-agent yaratadi; UI-agentlar shu nomlarga yozadi, yoʻq boʻlsa yumshoq ishlaydi)
- `N.ocrAvail()`→bool; `N.ocrLangs()`→JSON `{installed:["eng"],all:["uzb","uzb_cyrl","rus","eng"]}`; `N.ocrDownload(lang)` → `App.onOcr('dl',lang,'<pct>')`; `N.ocrRun(id, jpegB64, langsCsv)` → `App.onOcr('done',id,'{"text":"...","words":[{"t":"w","x":0,"y":0,"w":0,"h":0,"c":90}],"w":W,"h":H}')` yoki `App.onOcr('error',id,msg)`.
- `N.webOpen(url,title)` — ilova ichidagi brauzer (ZiyoNET/Mutolaa); yuklanmani ushlab kutubxonaga qoʻshadi → `App.onWeb('download','{"id":"...","name":"..."}')`, `App.onWeb('closed','')`.
- `N.googleSignIn(id)` → `App.onApi(id,'{"ok":true,"idToken":"...","email":"...","name":"...","picture":""}')` yoki `{"ok":false,"err":"..."}`; client ID `/api/config`.googleClientId dan (`N.googleClient(id)` bilan oldindan beriladi).
- `N.libConvert(uri)` — DjVu → PDF (server /api/convert) → `App.onLib('convert','{"ok":true,"id":"...","name":"..."}')`.
- `N.uzEngine()` → `'v2'|'mms'|'none'` (litsenziya: Premium audiokitob faqat 'v2' da).
- `N.ttsVoices()` → JSON `[{"lang":"ru-RU","name":"...","net":false}]`; `N.ttsInstall()` — ovoz oʻrnatish oynasi.
- `N.appMode(mode)` — Java tomonga rejim (pro|simple|kids|elder) — haptika/shrift uchun (ixtiyoriy).

## Server API shartnomasi (server-agent yaratadi)
- `GET /api/config` (bor) + yangi maydonlar: `googleClientId`, `features:{ocr:true,sources:true,djvu:true,...}`, `onboarding:{purposes:[...],modes:[...]}` (panelda tahrirlanadi), `minCode`.
- `POST /api/profile` `{dev,token,op:'get'|'set',profile:{name,gender:'m'|'f'|'',birthYear,lang:'uz'|'ru'|'en',purposes:[...],levels:{en:'B1',ru:'',uz:''},goal:{lang:'en',level:'C1',months:6},mode:'pro'|'simple'|'kids'|'elder',avatar}}` → `{ok,profile,updated}`; token = email/google tasdiqdan olingan acct token (ext49 `acct`).
- `POST /api/auth/google {dev, idToken}` (bor) → `{ok,token,email,name,picture,new}`; `POST /api/auth/email/start {dev,email,lang}` / `verify {dev,email,code}` (bor) → `{ok,token,email}`.
- `GET /api/sources?lang=uz` → `{ok,sources:[{id,title,desc,url,kind:'web'|'opds',lang,icon,free:true}]}`; panelda boshqariladi (odatiy: ZiyoNET kutubxonasi, Mutolaa, Gutenberg…).
- `GET /api/packs?since=<ts>` → `{ok,packs:[{id,title,kind:'dict'|'course'|'text'|'news',ver,size,url:'/api/pack/<id>.json',lang}]}`; `GET /api/pack/{id}.json` → paket JSON: `{kind:'dict',entries:[{en,uz,ru,pos,lvl,t,ex:[]}]}` yoki `{kind:'text',items:[{title,lang,text}]}`.
- `POST /api/convert` multipart (`file`, `dev`) → `application/pdf` (djvulibre `ddjvu -format=pdf`), ≤100 MB, soat 5 ta/dev.
- `GET /api/ocr/{lang}.traineddata` — tessdata_fast fayllari (deploy skripti GitHub dan oladi).
- `POST /api/stats {dev,token?,week:{days:[{d,xp,min,words,dict,read,err:{...}}]}}` → `{ok}` (dashboard uchun anonim).
- Panel: `/dashboard` (grafiklar), `/users` (profillar), `/content` (manbalar, paketlar, yangiliklar, onboarding, bayroqlar), `/security` (TOTP).

## Dizayn (M3, yorqin palitra) — design-agent ext54.css da, boshqalar shu tokenlardan foydalanadi
```
:root{--md-primary:#2F6BFF;--md-on-primary:#fff;--md-primary-container:#DCE6FF;--md-on-primary-container:#0A2A7A;
--md-secondary:#FF6B35;--md-secondary-container:#FFE3D6;--md-tertiary:#00B894;--md-tertiary-container:#CFF7EA;
--md-surface:#FBFBFE;--md-surface-1:#F3F5FC;--md-surface-2:#ECEFF9;--md-surface-3:#E4E8F5;--md-on-surface:#171B2A;--md-on-surface-var:#565B6E;--md-outline:#C4C8D8;
--md-error:#E5484D;--md-radius:20px;--md-radius-s:12px;--md-elev:0 2px 8px rgba(23,27,42,.08);
--bg:var(--md-surface);--surface:#fff;--ink:var(--md-on-surface);--muted:var(--md-on-surface-var);--line:#E1E4EF;--accent:var(--md-primary);--accent-soft:var(--md-primary-container);--rec:var(--md-secondary);--rec-soft:var(--md-secondary-container)}
:root[data-theme="dark"]{--md-primary:#9DB7FF;--md-on-primary:#0A2A7A;--md-primary-container:#1D3A8A;--md-on-primary-container:#DCE6FF;--md-secondary:#FFA07A;--md-secondary-container:#6B2E14;--md-tertiary:#5EE6BF;--md-tertiary-container:#005B47;
--md-surface:#101321;--md-surface-1:#171B2A;--md-surface-2:#1E2334;--md-surface-3:#262C3F;--md-on-surface:#E6E8F2;--md-on-surface-var:#AEB3C6;--md-outline:#4A5068;--bg:var(--md-surface);--surface:var(--md-surface-1);--ink:var(--md-on-surface);--muted:var(--md-on-surface-var);--line:#2B3146;--accent:var(--md-primary);--accent-soft:var(--md-primary-container)}
```
Shrift: Golos (assets/Golos.ttf allaqachon `@font-face`), sarlavha 22–28px/600, matn 16px, radius 20/12, FAB 56px, tabbar 80px «navigation bar» (ikonka + yorliq, faol holat pill).
