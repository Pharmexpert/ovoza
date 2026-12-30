/* nat.web.js — 11.15.0 · Ovoza veb adapteri.
   APK'da sahifa telefonga `window.Native` orqali murojaat qiladi. Brauzerda u yo'q, shuning uchun
   shu yerda o'sha 174 metodning veb muqobili turadi. index.base.html da:
       const N = window.Native || window.OVZ_NAT_WEB || {…}
   ya'ni Android'da hech narsa o'zgarmaydi, brauzerda esa shu obyekt ishlaydi.
   Hali ko'chirilmagan metod miss() ni chaqiradi: u xato bermaydi, faqat ro'yxatga yozadi —
   OVZ_NAT_WEB.__missing() hozirgacha nimalar so'ralganini qaytaradi. */
(function () {
  'use strict';
  /* 11.17 — mehmon rejimi: brauzerda kirish MAJBURIY EMAS (Akmal, 20.12.2026: «Roʻyxatdan
     oʻtmasdan sinab koʻrish kerak»). APK'da hech narsa oʻzgarmaydi: u yerda window.Native bor,
     shuning uchun bu blok umuman ishlamaydi. ext66 `OVZ_PRODUCT.authRequired` ni oʻqiydi, lekin u
     bizdan KEYIN eʼlon qilinishi mumkin — shuning uchun setter orqali ushlab turamiz. */
  if (!window.Native) {
    try {
      var _P0 = window.OVZ_PRODUCT;
      var fix = function (v) {
        var o = {}; for (var k in (v || {})) o[k] = v[k];
        o.authRequired = false; return o;
      };
      Object.defineProperty(window, 'OVZ_PRODUCT', {
        configurable: true,
        get: function () { return _P0; },
        set: function (v) { _P0 = fix(v); }
      });
      window.OVZ_PRODUCT = _P0 || {};
    } catch (e) {}
  }
  var P = (window.OVZ_PRODUCT || {});
  var MISS = Object.create(null);
  function miss(name) {
    MISS[name] = (MISS[name] || 0) + 1;
    if (MISS[name] === 1 && window.console) console.info('[nat.web] veb\'da hali yo\'q:', name);
  }
  function dl(name, blob) {
    try {
      var u = URL.createObjectURL(blob), a = document.createElement('a');
      a.href = u; a.download = name || 'ovoza'; document.body.appendChild(a); a.click();
      setTimeout(function () { document.body.removeChild(a); URL.revokeObjectURL(u); }, 400);
      return true;
    } catch (e) { return false; }
  }
  function b2blob(b64, mime) {
    var s = atob(String(b64 || '')), n = s.length, u = new Uint8Array(n);
    for (var i = 0; i < n; i++) u[i] = s.charCodeAt(i);
    return new Blob([u], { type: mime || 'application/octet-stream' });
  }
  function ls(k) { try { return localStorage.getItem('ovz:' + k); } catch (e) { return null; } }

  /* diktovka holati */
  var RECon = false, RECmr = null, RECstream = null, RECctx = null, RECan = null,
      RECtick = 0, REClvl = 0, REClang = 'uz';
  var ASSET = {};                 /* asset(nom) keshi: bir fayl bir marta oʻqiladi */
  /* ——— 11.19.3: real vaqtda diktovka ———
     Serverda oqimli (streaming) tanish yoʻq, lekin gapirib boʻlguncha kutish shart emas.
     Mikrofon sathi har 100 ms da oʻlchanadi; jim pauza sezilganda joriy boʻlak yopiladi
     va darhol yangisi boshlanadi. Har boʻlak oʻz webm sarlavhasi bilan toʻliq fayl —
     mustaqil tanilaveradi, kesim esa jimlikda boʻlgani uchun soʻz boʻlinmaydi.
     Tanilgan matn oʻsha zahoti onResult bilan maydonga qoʻshiladi: APK dagidek,
     foydalanuvchi gapirayotib matnni koʻradi. */
  var SEGq = [], SEGbusy = false, SEGgen = 0, SEGgot = false, SEGfin = false;
  var ASRqolgan = -1, ASRogoh = 0;        /* kunlik chegaradan qolgan soniya */
  var VADt0 = 0, VADsil = 0, VADvoice = false, VADfloor = 0;
  var VADring = [], VADri = 0, VAD_RING = 30;     /* oxirgi 3 soniya (100 ms × 30) */
  var SEG_MIN = 1100, SEG_MAX = 13000, SEG_SIL = 600, VAD_TH = 0.045, VAD_CAP = 0.35;
  function app() { return window.App || null; }
  function state(s, m) { var A = app(); if (A && A.onState) try { A.onState(s, m || ''); } catch (e) {} }
  /* 11.17: uchta argumentli hodisalar ham bor (onTr(id, ok, matn)) — hammasini uzatamiz */
  function fire(n) {
    var A = app(), x = [].slice.call(arguments, 1);
    if (A && A[n]) try { A[n].apply(A, x); } catch (e) {}
  }
  function toast(m) { var A = app(); if (A && A.onToast) try { A.onToast(m); } catch (e) {} else if (window.console) console.warn(m); }
  /* 11.19.4: ovoz chiqarish holati. Ilova «Tinglash» tugmasini shu hodisalar bilan
     boshqaradi (start → «toʻxtatish» belgisi, done → qaytadi). Ular yuborilmaganda
     tugma holatini koʻrsatmas va ikkinchi bosishda toʻxtatish oʻrniga ikkinchi ovoz
     qoʻshilib ketardi. */
  function ttsFire(s, m) {
    var A = app();
    if (A && A.onTts) { try { A.onTts(s, m || ''); } catch (e) {} return true; }
    return false;
  }
  function level() {
    if (!RECan) return;
    var b = new Uint8Array(RECan.frequencyBinCount); RECan.getByteTimeDomainData(b);
    var s = 0; for (var i = 0; i < b.length; i++) { var v = (b[i] - 128) / 128; s += v * v; }
    REClvl = Math.min(1, Math.sqrt(s / b.length) * 4);
    vad();
  }
  /* Shovqin darajasi (noise floor) — 11.19.4.
     Qatʼiy chegara shovqinli xonada ishlamaydi: 27.12 sinovida fon sathi 0,115 boʻlganda
     jimlik umuman sezilmadi va boʻlak 13 soniyagacha choʻzildi. Shuning uchun chegara
     fonga moslashadi: past sath tez, yuqori sath juda sekin oʻrtachalanadi. */
  function vadFloor() {
    VADring[VADri % VAD_RING] = REClvl; VADri++;
    /* Oynadagi eng past 4 sath; fon sifatida 4-chisi olinadi (≈10-foiz).
       Eng pastini olsak, mikrofonning bir lahzalik uzilishi (Bluetooth, shovqin
       bostirgich) fonni nolga tushirib, 3 soniya davomida kesimni toʻxtatib qoʻyardi. */
    var a0 = 1, a1 = 1, a2 = 1, a3 = 1, n = VADring.length, i, v;
    for (i = 0; i < n; i++) {
      v = VADring[i];
      if (v < a0) { a3 = a2; a2 = a1; a1 = a0; a0 = v; }
      else if (v < a1) { a3 = a2; a2 = a1; a1 = v; }
      else if (v < a2) { a3 = a2; a2 = v; }
      else if (v < a3) { a3 = v; }
    }
    var m = n >= 10 ? a3 : a0;
    VADfloor = m > VAD_CAP ? VAD_CAP : m;
  }
  function vadTh() { return Math.max(VAD_TH, VADfloor * 1.6 + 0.02); }
  /* jim pauza — boʻlakni yopish vaqti */
  function vad() {
    if (!RECon || !RECmr || RECmr.state !== 'recording') return;
    vadFloor();
    var now = Date.now(), dur = now - VADt0, th = vadTh();
    if (REClvl >= th * 1.35) { VADvoice = true; VADsil = 0; }   /* ovoz — chegaradan sezilarli yuqori */
    else if (REClvl < th && VADvoice && !VADsil) VADsil = now;  /* jimlik boshlandi */
    if (dur < SEG_MIN) return;
    /* Boʻlak choʻzilgan sari qisqaroq pauza ham kesim uchun yetarli: uzluksiz
       gapirilganda foydalanuvchi 13 soniya kutib qolmaydi, kesim esa baribir
       jimlikka tushadi — soʻz boʻlinmaydi. */
    var sil = dur > 8000 ? 260 : dur > 5000 ? 380 : SEG_SIL;
    if ((VADvoice && VADsil && now - VADsil >= sil) || dur >= SEG_MAX) cut();
  }
  function vadReset() { VADt0 = Date.now(); VADsil = 0; VADvoice = false; }
  function cut() {
    var mr = RECmr; if (!mr || mr.state !== 'recording') return;
    RECmr = null;                                  /* vad ikki marta kesmasin */
    try { mr.stop(); } catch (e) { RECmr = mr; }
  }
  function freeMic() {
    try { if (RECtick) clearInterval(RECtick); } catch (e) {}
    RECtick = 0; REClvl = 0; RECan = null;
    try { if (RECctx) RECctx.close(); } catch (e) {}
    RECctx = null;
    try { if (RECstream) RECstream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {}
    RECstream = null; RECmr = null;
  }
  /* ===================== 11.19.7 · Audiolar (veb) =====================
     Ilovada bu boʻlim Java bilan ishlangan (18 ta `au*` chaqiruvi), brauzerda
     esa hammasi stub edi — «Audiolar» ochilmas, hujjatdan MP3 yasab boʻlmasdi.
     Bu yerda butun boʻlim brauzer vositalari bilan qayta qurilgan:
       • ovoz — serverdagi TTS (/api/web/tts), gap-gap sintez qilinadi;
       • saqlash — IndexedDB (localStorage ga sigʻmaydi: bir audio bir necha MB);
       • ijro — bitta <audio> elementi, boʻlaklar ketma-ket qoʻyiladi. Shu sababli
         izlash (seek) aniq ishlaydi: MP3 larni yelimlab qoʻyilsa, sarlavhasiz
         faylda `currentTime` ishonchsiz boʻlardi.
     Ilova `auList/auMeta/auState` ni SINXRON chaqiradi, shuning uchun roʻyxat va
     metama'lumot xotirada keshda turadi; IndexedDB ga yozish fonda ketadi. */
  /* Audiolar roʻyxati ochiq boʻlsa — qayta chizamiz (ilova `auRender` ni beradi) */
  function auQayta() {
    try {
      var el = document.getElementById('au');
      if (typeof window.auRender === 'function' && el && el.classList.contains('on')) window.auRender();
    } catch (e) {}
  }

  var AUD = {
    DB: 'ovz_au', VER: 1,
    recs: [],            /* [{id,title,text,lang,rate,dur,segments,parts,created}] */
    db: null,
    el: null,            /* <audio> */
    cur: null,           /* ochilgan yozuv */
    blobs: [],           /* joriy yozuv boʻlaklari: Blob[] */
    urls: [],
    idx: 0,              /* joriy boʻlak */
    base: 0,             /* joriy boʻlakdan oldingi vaqt, ms */
    want: false,         /* ijro soʻralganmi */
    sp: 1, loop: false,
    synth: null,         /* {stop:false} */

    open: function () {
      var self = this;
      if (self.db) return Promise.resolve(self.db);
      return new Promise(function (ok, no) {
        var r = indexedDB.open(self.DB, self.VER);
        r.onupgradeneeded = function () {
          var d = r.result;
          if (!d.objectStoreNames.contains('rec')) d.createObjectStore('rec', { keyPath: 'id' });
          if (!d.objectStoreNames.contains('blob')) d.createObjectStore('blob');
        };
        r.onsuccess = function () { self.db = r.result; ok(self.db); };
        r.onerror = function () { no(r.error); };
      });
    },
    tx: function (store, mode) {
      return this.open().then(function (d) { return d.transaction(store, mode).objectStore(store); });
    },
    load: function () {
      var self = this;
      return self.tx('rec', 'readonly').then(function (st) {
        return new Promise(function (ok) {
          var r = st.getAll();
          r.onsuccess = function () {
            self.recs = (r.result || []).sort(function (a, b) { return (b.created || 0) - (a.created || 0); });
            ok(self.recs);
          };
          r.onerror = function () { ok([]); };
        });
      }).catch(function () { return []; });
    },
    put: function (rec) {
      return this.tx('rec', 'readwrite').then(function (st) { st.put(rec); }).catch(function () {});
    },

    /* ——— Qurilmalar orasida sinxronlash (11.20) ———
       Ovozning oʻzi (MP3 boʻlaklari) yuborilmaydi: bir kitob bobi oʻnlab MB
       boʻladi va foydalanuvchining fayl kvotasini yeb qoʻyardi. Faqat yozuv
       tavsifi — nomi, matni, tili, tezligi — sinxronlanadi; boshqa qurilmada
       yozuv roʻyxatda koʻrinadi va ochilganda ovoz shu yerda qayta yasaladi.
       Oʻchirilganlar «qabr toshi» (ochirilgan) roʻyxatida 30 kun saqlanadi,
       shunda oʻchirish ham tarqaladi. */
    SNOM: 'audio',
    ochirilgan: [],
    sYuk: null,
    meta: function (r) {
      return { id: r.id, title: r.title, text: r.text, lang: r.lang,
               rate: r.rate || 1, created: r.created || 0, src: r.src || 'doc' };
    },
    syncPull: function () {
      var self = this;
      return fetch('/api/web/sync/' + self.SNOM, { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          if (!j || !j.bor || !j.data) return false;
          var R = null;
          try { R = JSON.parse(j.data); } catch (e) { return false; }
          if (!R || !R.recs) return false;
          var bor = {}, i;
          for (i = 0; i < self.recs.length; i++) bor[self.recs[i].id] = 1;
          var och = {};
          self.ochirilgan = (R.ochirilgan || []).concat(self.ochirilgan)
            .filter(function (x) { return x && x.id && Date.now() - (x.t || 0) < 30 * 86400000; });
          for (i = 0; i < self.ochirilgan.length; i++) och[self.ochirilgan[i].id] = 1;
          var qoshildi = 0;
          for (i = 0; i < R.recs.length; i++) {
            var u = R.recs[i];
            if (!u || !u.id || bor[u.id] || och[u.id] || !u.text) continue;
            var rec = { id: u.id, title: u.title || 'Audio', text: u.text,
                        lang: u.lang || 'uz', rate: u.rate || 1, dur: 0, durs: [],
                        parts: 0, segments: [], created: u.created || Date.now(),
                        src: u.src || 'doc', bulut: 1 };
            self.recs.push(rec); self.put(rec); qoshildi++;
          }
          /* Oʻchirilganlarni mahalliydan ham olib tashlaymiz. `del()` self.recs ni
             qaytadan yigʻadi, shuning uchun aylanishda nusxa boʻyicha yuramiz —
             aks holda har oʻchirishda keyingi yozuv oʻtkazib yuborilardi. */
          if (self.ochirilgan.length) {
            var hammasi = self.recs.slice(), qolgan = [];
            for (i = 0; i < hammasi.length; i++) {
              if (och[hammasi[i].id]) { self.del(hammasi[i].id); continue; }
              qolgan.push(hammasi[i]);
            }
            self.recs = qolgan;
          }
          self.recs.sort(function (a, b) { return (b.created || 0) - (a.created || 0); });
          if (qoshildi) auQayta();
          return true;
        })
        .catch(function () { return false; });
    },
    syncPush: function () {
      var self = this;
      clearTimeout(self.sYuk);
      self.sYuk = setTimeout(function () {
        var p = { v: 1, recs: self.recs.slice(0, 300).map(function (r) { return self.meta(r); }),
                  ochirilgan: self.ochirilgan.slice(-300) };
        var txt;
        try { txt = JSON.stringify(p); } catch (e) { return; }
        if (txt.length > 4 * 1024 * 1024) return;
        fetch('/api/web/sync/' + self.SNOM, {
          method: 'PUT', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json' }, body: txt
        }).catch(function () {});
      }, 2500);
    },
    /* bulutdan kelgan yozuv — ovozini shu qurilmada qayta yasaymiz */
    rebuild: function (rec) {
      var self = this;
      if (self.synth) { fire('onAuErr', 'Avvalgi sintez tugamadi'); return; }
      var parts = (String(rec.text || '').match(/[^.!?…]+[.!?…]+[\s"'»)\]]*|[^.!?…]+$/g) || [])
        .map(function (x) { return x.replace(/\s+/g, ' ').trim(); }).filter(auOqilar);
      if (!parts.length) { fire('onAuErr', 'Matn yoʻq'); return; }
      var job = { stop: false, keep: false };
      self.synth = job;
      var segs = [], durs = [], t = 0, i = 0, n = parts.length;
      var step = function () {
        if (job.stop) { self.synth = null; fire('onAuErr', 'Bekor qilindi'); return; }
        if (i >= n) {
          self.synth = null;
          /* barcha boʻlak oʻtkazib yuborilgan boʻlsa — boʻsh yozuv saqlanmasin */
          if (!durs.length) { fire('onAuErr', 'Matnda oʻqiladigan soʻz topilmadi'); return; }
          rec.segments = segs; rec.durs = durs; rec.parts = durs.length; rec.dur = t;
          delete rec.bulut;
          self.put(rec).then(function () {
            auQayta();
            W.auOpen(rec.id);
          });
          return;
        }
        fire('onAuProg', i, n);
        auTts(parts[i], rec.lang, rec.rate || 1)
          .then(function (b) { return auDur(b).then(function (ms) { return { b: b, ms: ms }; }); })
          .then(function (x) {
            var ms = x.ms || Math.max(900, parts[i].length * 65);
            segs.push({ t0: t, t1: t + ms, text: parts[i] });
            durs.push(ms); t += ms;
            return self.putBlob(rec.id + '|' + (durs.length - 1), x.b);
          })
          .then(function () { i++; step(); })
          .catch(function (e) {
            /* 422 «bu boʻlakda oʻqiladigan soʻz yoʻq» — bitta boʻlak tufayli
               butun audiokitob bekor boʻlmasin: oʻtkazib, davom etamiz
               (30.12.2026; avval uzun hujjatda bir necha daqiqalik ish
               bitta belgili boʻlak sababli yoʻqqa chiqardi). */
            if (e && e.kod === 422) { i++; step(); return; }
            self.synth = null; fire('onAuErr', 'Ovoz xizmati javob bermadi');
          });
      };
      step();
    },
    putBlob: function (key, b) {
      return this.tx('blob', 'readwrite').then(function (st) { st.put(b, key); }).catch(function () {});
    },
    getBlobs: function (rec) {
      var self = this;
      return self.tx('blob', 'readonly').then(function (st) {
        var out = [], n = rec.parts || 0;
        return new Promise(function (ok) {
          if (!n) { ok([]); return; }
          var left = n;
          for (var i = 0; i < n; i++) (function (i) {
            var r = st.get(rec.id + '|' + i);
            r.onsuccess = function () { out[i] = r.result || null; if (!--left) ok(out); };
            r.onerror = function () { out[i] = null; if (!--left) ok(out); };
          })(i);
        });
      }).catch(function () { return []; });
    },
    del: function (id) {
      var self = this, rec = self.find(id);
      self.recs = self.recs.filter(function (x) { return x.id !== id; });
      self.tx('rec', 'readwrite').then(function (st) { st.delete(id); }).catch(function () {});
      if (rec) self.tx('blob', 'readwrite').then(function (st) {
        for (var i = 0; i < (rec.parts || 0); i++) st.delete(id + '|' + i);
      }).catch(function () {});
    },
    find: function (id) {
      for (var i = 0; i < this.recs.length; i++) if (this.recs[i].id === id) return this.recs[i];
      return null;
    },
    audio: function () {
      var self = this;
      if (self.el) return self.el;
      var a = new Audio();
      a.preload = 'auto';
      a.onended = function () { self.next(); };
      a.onerror = function () { self.next(); };
      self.el = a;
      return a;
    },
    freeUrls: function () {
      this.urls.forEach(function (u) { try { URL.revokeObjectURL(u); } catch (e) {} });
      this.urls = [];
    },
    /* boʻlakni qoʻyish; ofs — shu boʻlak ichidagi boshlanish nuqtasi (ms) */
    goPart: function (i, ofs) {
      var self = this, rec = self.cur;
      if (!rec) return;
      if (i < 0) i = 0;
      if (i >= self.blobs.length) {              /* oxiriga yetdi */
        if (self.loop) { self.goPart(0, 0); return; }
        self.want = false; self.idx = Math.max(0, self.blobs.length - 1);
        self.base = self.upto(self.idx);
        try { self.audio().pause(); } catch (e) {}
        return;
      }
      var b = self.blobs[i];
      if (!b) { self.goPart(i + 1, 0); return; }
      self.idx = i; self.base = self.upto(i);
      var a = self.audio();
      var u = URL.createObjectURL(b);
      self.urls.push(u);
      if (self.urls.length > 4) { try { URL.revokeObjectURL(self.urls.shift()); } catch (e) {} }
      a.src = u;
      a.playbackRate = self.sp;
      var go = function () {
        a.removeEventListener('loadedmetadata', go);
        if (ofs > 0) { try { a.currentTime = ofs / 1000; } catch (e) {} }
        if (self.want) a.play().catch(function () {});
      };
      a.addEventListener('loadedmetadata', go);
      a.load();
    },
    next: function () { if (this.cur) this.goPart(this.idx + 1, 0); },
    upto: function (i) {
      var d = (this.cur && this.cur.durs) || [], s = 0;
      for (var k = 0; k < i && k < d.length; k++) s += d[k] || 0;
      return s;
    },
    pos: function () {
      var a = this.el;
      var t = (a && isFinite(a.currentTime)) ? a.currentTime * 1000 : 0;
      return Math.round(this.base + t);
    }
  };
  /* roʻyxat IndexedDB dan kech keladi — tayyor boʻlgach ekranni yangilaymiz */
  try {
    AUD.load().then(function (l) {
      /* kirgan boʻlsa — boshqa qurilmalardagi yozuvlarni olib kelamiz */
      setTimeout(function () {
        AUD.syncPull().then(function (b) {
          if (b) {
            try { if (typeof window.auRender === 'function' && document.getElementById('au')
                       && document.getElementById('au').classList.contains('on')) window.auRender(); } catch (e) {}
          }
        });
      }, 1200);
      if (!l || !l.length) return;
      try { if (typeof window.auRender === 'function' && document.getElementById('au')
                 && document.getElementById('au').classList.contains('on')) window.auRender(); } catch (e) {}
      /* bosh menyu plitkasidagi «N ta yozuv» — IndexedDB kech kelgani uchun 0 boʻlib
         qolardi; ekran tayyor boʻlgach bir-ikki marta qayta chizamiz */
      var k = 0, iv = setInterval(function () {
        if (++k > 6) { clearInterval(iv); return; }
        try {
          var h = document.getElementById('hub');
          if (typeof window.hubRender === 'function' && h && h.classList.contains('on')) {
            window.hubRender(); clearInterval(iv);
          }
        } catch (e) { clearInterval(iv); }
      }, 700);
    });
  } catch (e) {}

  /* Boʻlakda oʻqiladigan belgi bormi: harf yoki raqam. Faqat tinish belgisi,
     chiziq, nuqta yoki emojidan iborat boʻlak TTS ga yuborilmaydi — server
     unda oʻqiladigan soʻz topmay 422 qaytaradi (30.12.2026).
     \p{L} ishlatilmadi: bu fayl eski WebView'larda ham ishlashi kerak. */
  var AU_OQ = /[0-9A-Za-z\u00C0-\u024F\u0370-\u03FF\u0400-\u04FF\u0600-\u06FF\u4E00-\u9FFF]/;
  function auOqilar(x) { return AU_OQ.test(String(x || '')); }

  /* matnni gaplarga ajratib, serverdan ovoz oladi */
  function auTts(text, lang, rate, urinish) {
    return fetch('/api/web/tts', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: String(text || ''), speed: rate || 1, fmt: 'mp3',
                             voice: (String(lang || 'uz').slice(0, 2) === 'uz') ? TTS.voice : undefined,
                             lang: (String(lang || 'uz').slice(0, 2) === 'uz') ? undefined : String(lang).slice(0, 2) })
    }).then(function (r) {
      if (r.ok) return r.blob();
      /* 429 — daqiqalik soʻrov chegarasi. Uzun hujjatda gaplar ketma-ket
         soʻraladi, shuning uchun kutib qayta urinamiz (kunlik chegara boʻlsa
         serverning oʻzi boshqa matn qaytaradi va qayta urinish ham 429 beradi). */
      if (r.status === 429 && (urinish || 0) < 3) {
        return new Promise(function (ok) { setTimeout(ok, 6000 + 4000 * (urinish || 0)); })
          .then(function () { return auTts(text, lang, rate, (urinish || 0) + 1); });
      }
      var err = new Error('tts ' + r.status); err.kod = r.status; throw err;
    });
  }
  /* MP3 davomiyligi (ms) */
  function auDur(blob) {
    return new Promise(function (ok) {
      var u = URL.createObjectURL(blob), a = new Audio();
      var done = function (v) { try { URL.revokeObjectURL(u); } catch (e) {} ok(v); };
      var t = setTimeout(function () { done(0); }, 8000);
      a.onloadedmetadata = function () {
        clearTimeout(t);
        done(isFinite(a.duration) ? Math.round(a.duration * 1000) : 0);
      };
      a.onerror = function () { clearTimeout(t); done(0); };
      a.preload = 'metadata'; a.src = u;
    });
  }

  /* ——— server API va Google bilan kirish ———————————————————————————————— */
  var MT = { ok: undefined, said: 0 };            /* tarjima modeli holati (server) */
  var GCL = '';                                   /* Google client ID (ilova sozlamasidan) */
  /* 11.17: ilova hali /config ni oʻqimagan boʻlsa ham kirish ishlashi uchun — serverdan oʻzimiz olamiz */
  var cfgP = null;
  function clientId() {
    if (GCL) return Promise.resolve(GCL);
    if (!cfgP) cfgP = fetch('/api/config', { credentials: 'same-origin' })
      .then(function (r) { return r.json(); })
      .then(function (c) { if (!GCL && c && c.googleClientId) GCL = String(c.googleClientId); return GCL; })
      .catch(function () { return GCL; });
    return cfgP;
  }
  try { clientId(); } catch (e) {}
  var gisP = null;
  function gisLoad() {
    if (gisP) return gisP;
    gisP = new Promise(function (ok, no) {
      if (window.google && google.accounts && google.accounts.id) { ok(); return; }
      var s = document.createElement('script');
      s.src = 'https://accounts.google.com/gsi/client';
      s.async = true; s.defer = true;
      s.onload = function () { ok(); };
      s.onerror = function () { no(new Error('gsi')); };
      document.head.appendChild(s);
    });
    return gisP;
  }

  /* ——— o'zbekcha ovoz: /api/web/tts ——————————————————————————————————— */
  var TTS = { voice: 'base', have: ['base', 'fem', 'male'], list: [], rate: 1, au: null, gen: 0 };
  var TTSsaved = false;
  try { var sv = localStorage.getItem('ovz:uzvoice'); if (sv) { TTS.voice = sv; TTSsaved = true; } } catch (e) {}
  try {
    fetch('/api/web/tts').then(function (r) { return r.json(); }).then(function (j) {
      if (j && j.ovozlar && j.ovozlar.length) {
        TTS.list = j.ovozlar;
        TTS.have = j.ovozlar.map(function (o) { return o.id; });
        if (!TTSsaved || TTS.have.indexOf(TTS.voice) < 0) TTS.voice = j.odatiy || TTS.have[0];
      }
    }).catch(function () {});
  } catch (e) {}

  /* 11.17 — uchala til ham serverda oʻqiladi. Rus/ingliz uchun Piper ovozlari (til «lang»
     orqali tanlanadi); server javob bermasa brauzerning oʻz ovoziga qaytamiz. */
  function srvSpeak(text, lang) {
    if (!text) return;
    var L = String(lang || 'uz').slice(0, 2);
    var g = ++TTS.gen;
    try { if (TTS.au) { TTS.au.pause(); TTS.au = null; } } catch (e) {}
    var body = { text: text, speed: TTS.rate || 1, fmt: 'mp3' };
    if (L === 'uz') body.voice = TTS.voice; else body.lang = L;
    fetch('/api/web/tts', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    }).then(function (r) {
      if (!r.ok) throw new Error('tts ' + r.status);
      return r.blob();
    }).then(function (b) {
      if (g !== TTS.gen) return;                      /* oradan to'xtatilgan bo'lsa — tashlab yuboriladi */
      var au = new Audio(URL.createObjectURL(b));
      TTS.au = au;
      au.onended = au.onerror = function () { if (g === TTS.gen) { TTS.au = null; ttsFire('done'); } };
      ttsFire('start');
      au.play().catch(function () {
        if (g !== TTS.gen) return;
        TTS.au = null; ttsFire('done');
        if (!ttsFire('error', 'Ovozni qoʻyib boʻlmadi — sahifada bir marta bosing')) toast('Ovozni qoʻyib boʻlmadi');
      });
    }).catch(function (e) {
      if (g !== TTS.gen) return;
      if (L !== 'uz' && browserSpeak(text, L)) return;
      ttsFire('done');
      if (!ttsFire('error', 'Ovoz xizmati javob bermadi')) toast('Ovoz xizmati javob bermadi');
    });
  }
  function uzSpeak(text) { srvSpeak(text, 'uz'); }
  function browserSpeak(text, L) {
    try {
      var u = new SpeechSynthesisUtterance(text);
      u.lang = L === 'ru' ? 'ru-RU' : 'en-US';
      u.rate = Math.max(0.5, Math.min(2, TTS.rate || 1));
      u.onstart = function () { ttsFire('start'); };
      u.onend = u.onerror = function () { ttsFire('done'); };
      speechSynthesis.cancel(); speechSynthesis.speak(u);
      return true;
    } catch (e) { return false; }
  }

  /* ——— o'qish rejimi: gap ketidan gap, keyingisi oldindan tayyorlanadi ————— */
  var RD = { gen: 0, au: null };

  function ttsUrl(text, lang) {
    var L = String(lang || 'uz');
    if (L.indexOf('uz') !== 0) return Promise.resolve(null);       /* ru/en — brauzer ovozi */
    return fetch('/api/web/tts', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: text, speed: TTS.rate || 1, voice: TTS.voice, fmt: 'mp3' })
    }).then(function (r) { if (!r.ok) throw new Error('tts ' + r.status); return r.blob(); })
      .then(function (b) { return URL.createObjectURL(b); });
  }

  function readStop() {
    RD.gen++;
    try { if (RD.au) { RD.au.pause(); RD.au.src = ''; RD.au = null; } } catch (e) {}
    try { speechSynthesis.cancel(); } catch (e) {}
  }

  function read(list, lang, from) {
    readStop();
    if (!list) return;
    var g = ++RD.gen, uz = String(lang || 'uz').indexOf('uz') === 0;
    fire('onRead', 'engine', uz ? 'ovoza-server' : 'brauzer');
    var next = uz ? ttsUrl(list[from], lang) : null;

    function step(i) {
      if (g !== RD.gen) return;
      if (i >= list.length) { fire('onRead', 'done', ''); return; }
      fire('onRead', 'idx', String(i));
      if (!uz) {
        try {
          var u = new SpeechSynthesisUtterance(String(list[i] || ''));
          u.lang = String(lang).indexOf('ru') === 0 ? 'ru-RU' : 'en-US';
          u.rate = Math.max(0.5, Math.min(2, TTS.rate || 1));
          u.onend = function () { step(i + 1); };
          u.onerror = function () { step(i + 1); };
          speechSynthesis.speak(u);
        } catch (e) { step(i + 1); }
        return;
      }
      var cur = next;
      next = (i + 1 < list.length) ? ttsUrl(list[i + 1], lang) : null;   /* keyingisi fonda tayyorlanadi */
      cur.then(function (url) {
        if (g !== RD.gen) return;
        var au = new Audio(url); RD.au = au;
        au.onended = function () { try { URL.revokeObjectURL(url); } catch (e) {} step(i + 1); };
        au.onerror = function () { try { URL.revokeObjectURL(url); } catch (e) {} step(i + 1); };
        au.play().catch(function () { step(i + 1); });
      }).catch(function () {
        if (g !== RD.gen) return;
        fire('onRead', 'error', 'Ovoz xizmati javob bermadi');
      });
    }
    step(from);
  }

  /* boʻlakni navbatga qoʻyish: tartib saqlanishi uchun bittalab yuboriladi */
  function segPush(blob, fin) {
    SEGq.push({ b: blob, f: !!fin, g: SEGgen, l: REClang });
    segPump();
  }
  function segEnd() { SEGbusy = false; SEGfin = false; state('idle'); }
  function segPump() {
    if (SEGbusy || !SEGq.length) return;
    var it = SEGq.shift();
    SEGbusy = true;
    if (it.r && !it.waited) {            /* qayta urinish — server boʻshashiga biroz vaqt */
      it.waited = 1; SEGbusy = false; SEGq.unshift(it);
      setTimeout(segPump, 900);
      return;
    }
    fetch('/api/web/asr?lang=' + encodeURIComponent(it.l), {
      method: 'POST', body: it.b, credentials: 'same-origin',
      headers: { 'Content-Type': it.b.type || 'application/octet-stream' }
    })
      .then(function (r) {
        if (r.ok) return r.json();
        return r.text().then(function (t) {
          var d = t;
          try { d = (JSON.parse(t) || {}).detail || t; } catch (x) {}
          var err = new Error(String(d || r.status));
          err.kod = r.status;                      /* holat kodi xabarda boʻlmaydi */
          throw err;
        });
      })
      .then(function (j) {
        if (it.g !== SEGgen) return;               /* eskirgan yozuvning javobi */
        var t = String((j && j.text) || '').trim();
        if (t) { SEGgot = true; fire('onResult', JSON.stringify({ text: t })); }
        else if (it.f && !SEGgot) toast('Hech narsa eshitilmadi');
        /* qolgan kunlik chegara — tugashidan oldin ogohlantiramiz */
        if (j && typeof j.qolgan === 'number') {
          ASRqolgan = j.qolgan;
          if (j.qolgan > 0 && j.qolgan < 120 && !ASRogoh) {
            ASRogoh = 1;
            toast('Kunlik ovoz chegarasidan ' + Math.round(j.qolgan) + ' soniya qoldi');
          }
        }
      })
      .catch(function (e) {
        if (it.g !== SEGgen) return;
        var kod = (e && e.kod) || 0, m = String((e && e.message) || e);
        /* 11.19.9: avval 429 ham «javob bermadi» deb koʻrsatilardi — xabar
           javob matnida edi, kod esa yoʻq edi. Endi sabab aniq aytiladi. */
        if (kod === 429) {
          if (/kunlik/i.test(m)) {
            RECon = false;                         /* chegara tugadi — yozishdan maʼno yoʻq */
            try { W.stop(); } catch (x) {}
            toast('Kunlik ovoz chegarasi tugadi. Hisobga kirsangiz chegara kattaroq boʻladi.');
          } else if (!it.r) { it.r = 1; SEGq.unshift(it); }   /* juda koʻp soʻrov — sekinlashamiz */
          else toast('Juda koʻp soʻrov — bir oz kuting');
          return;
        }
        if (kod === 413) { toast('Yozuv juda uzun — qisqaroq gapiring'); return; }
        if (!it.r) { it.r = 1; SEGq.unshift(it); return; }    /* server band — bir marta qayta */
        toast('Tanish xizmati javob bermadi — yozuv davom etmoqda');
      })
      .then(function () {
        SEGbusy = false;
        if (SEGq.length) { segPump(); return; }
        if (it.f || (SEGfin && !RECon)) segEnd();
      });
  }
  /* bitta MediaRecorder = bitta boʻlak; yopilgach navbatga tushadi va yangisi boshlanadi */
  function mkRec(st) {
    var mime = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg;codecs=opus']
      .filter(function (m) { try { return MediaRecorder.isTypeSupported(m); } catch (e) { return false; } })[0];
    var mr = mime ? new MediaRecorder(st, { mimeType: mime, audioBitsPerSecond: 32000 }) : new MediaRecorder(st);
    var buf = [];
    var ptmr = 0, pbusy = false, pgen = SEGgen, plast = '';
    /* ——— 11.19.5: oraliq (jonli) natija ———
       Akmal (27.12): «diktovka qilganimni koʻrmayapman, yozuvlar koʻz oldimda
       paydo boʻlmayapti». Boʻlak yopilishini kutmasdan, har 1,2 soniyada shu
       boʻlakning HOZIRGACHA yigʻilgan audiosi `?partial=1` bilan yuboriladi.
       Server bunday soʻrovni kunlik hisobga qoʻshmaydi. Natija onPartial bilan
       ekranga chiqadi va boʻlak yopilganda aniq matn bilan almashadi. */
    function pSend() {
      if (pbusy || !RECon || pgen !== SEGgen || mr !== RECmr) return;
      if (mr.state !== 'recording' || !buf.length) return;
      /* 11.19.9: yakuniy boʻlak tanilayotganda oraliq soʻrov yuborilmaydi —
         serverda atigi ikkita tanuvchi ishchi bor va oraliqlar ularni egallab,
         yakuniy soʻrov «javob bermadi» xatosini berardi (Akmal, 27.12). */
      if (SEGbusy || SEGq.length) return;
      var yosh = Date.now() - VADt0;
      if (yosh < 800) return;                            /* juda qisqa — maʼnosi yoʻq */
      if (yosh > 9000) return;                           /* boʻlak uzayib ketdi — tez orada yopiladi */
      var b = new Blob(buf.slice(), { type: buf[0].type || 'audio/webm' });
      if (b.size < 900 || b.size > 900000) return;       /* jimlik yoki juda katta */
      pbusy = true;
      fetch('/api/web/asr?partial=1&lang=' + encodeURIComponent(REClang), {
        method: 'POST', body: b, credentials: 'same-origin',
        headers: { 'Content-Type': b.type || 'application/octet-stream' }
      })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          if (!j || pgen !== SEGgen || mr !== RECmr) return;
          var t = String((j && j.text) || '').trim();
          if (t && t !== plast) { plast = t; fire('onPartial', JSON.stringify({ partial: t })); }
        })
        .catch(function () {})
        .then(function () { pbusy = false; });
    }
    function pStop() { if (ptmr) { clearInterval(ptmr); ptmr = 0; } }
    mr.onstart = function () { pStop(); ptmr = setInterval(pSend, 1200); };
    mr.ondataavailable = function (e) { if (e.data && e.data.size) buf.push(e.data); };
    mr.onstop = function () {
      pStop();
      var parts = buf.slice(); buf = [];
      var last = !RECon;                           /* stop() bosilgan — bu oxirgi boʻlak */
      var hadVoice = VADvoice;
      if (last) { freeMic(); SEGfin = true; }
      var blob = parts.length ? new Blob(parts, { type: parts[0].type || 'audio/webm' }) : null;
      /* ovoz eshitilmagan qisqa boʻlak (toʻxtatish paytidagi jimlik) — serverga yuborilmaydi */
      if (blob && !hadVoice && blob.size < 2600) blob = null;
      if (blob) segPush(blob, last);
      else if (last && !SEGbusy && !SEGq.length) segEnd();
      if (!last && RECon) {
        try { RECmr = mkRec(RECstream); RECmr.start(400); vadReset(); }
        catch (e) { RECon = false; freeMic(); segEnd(); }
      }
    };
    return mr;
  }


  /* ——— Kutubxona (veb) ——————————————————————————————————————————————— */
  /* ——— Qurilmalar orasida sinxronlash (11.18) ———
     Qaydlar localStorage'da saqlanadi, shuning uchun telefonda yozilgani
     kompyuterda koʻrinmasdi. Ilovaning oʻzida tayyor mexanizm bor:
     `__o42.qdPack()` hamma qaydni bitta obyektga yigʻadi, `__o42.qdMerge()`
     esa ikki qurilmanikini birlashtiradi — har bir qayd vaqt belgisi boʻyicha,
     oʻchirilganlari qaytmaydi. Biz faqat shu obyektni serverga qoʻyamiz va
     olib kelamiz; birlashtirish mantigʻiga tegmaymiz. */
  var SYNC = {
    NOM: 'qaydlar',
    tmr: 0,
    busy: false,
    oxirgi: '',          /* oxirgi yuborilgan nusxa — bir xili qayta yuborilmasin */
    yoqiq: false,        /* faqat kirgan foydalanuvchida */

    o42: function () { return window.__o42 || null; },

    pack: function () {
      var m = this.o42();
      if (!m || !m.qdPack) return null;
      try { return m.qdPack(); } catch (e) { return null; }
    },

    /* serverdan olib, ilovaga birlashtiradi */
    pull: function () {
      var self = this;
      return fetch('/api/web/sync/' + self.NOM, { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          if (!j || !j.bor || !j.data) return false;
          var m = self.o42();
          if (!m || !m.qdMerge) return false;
          var R = null;
          try { R = JSON.parse(j.data); } catch (e) { return false; }
          if (!R || !R.index) return false;
          try {
            m.qdMerge(R);
            var ink = R.ink || {};
            for (var id in ink) { W.save('ink_' + id + '.json', ink[id]); }
          } catch (e) { return false; }
          return true;
        })
        .catch(function () { return false; });
    },

    /* ilovadagi holatni serverga qoʻyadi (kechikish bilan) */
    push: function () {
      var self = this;
      if (!self.yoqiq || self.busy) return;
      var p = self.pack();
      if (!p || !p.index) return;
      var txt;
      try { txt = JSON.stringify(p); } catch (e) { return; }
      if (txt === self.oxirgi) return;
      if (txt.length > 8 * 1024 * 1024) return;   /* server chegarasi */
      self.busy = true;
      fetch('/api/web/sync/' + self.NOM, {
        method: 'PUT', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' }, body: txt
      }).then(function (r) {
        self.busy = false;
        if (r.ok) self.oxirgi = txt;
      }).catch(function () { self.busy = false; });
    },

    /* qayd oʻzgarganda chaqiriladi — 3 soniya tinchlikdan keyin yuboriladi */
    kech: function () {
      var self = this;
      clearTimeout(self.tmr);
      self.tmr = setTimeout(function () { self.push(); }, 3000);
    },

    /* ——— Kutubxona holati: oʻqilgan sahifa, xatchoʻplar, saralanganlar ———
       Bu maʼlumot `lbState` va `lbNotes` kalitlarida (localStorage'da) yotadi va
       `N.save` orqali oʻtmaydi, shuning uchun `backupChanged` chaqirilmaydi.
       Oʻzgarishni oʻzimiz kuzatamiz: har 8 soniyada nusxasini solishtiramiz. */
    KNOM: 'kutubxona',
    koxirgi: '',
    kbusy: false,

    kpack: function () {
      var st = {}, nt = [];
      try { st = JSON.parse(localStorage.getItem('lbState') || '{}') || {}; } catch (e) {}
      try { nt = JSON.parse(localStorage.getItem('lbNotes') || '[]') || []; } catch (e) {}
      if (!st.prog && !nt.length && !st.fav) return null;
      return {
        prog: st.prog || {}, fav: st.fav || {}, tags: st.tags || {},
        open: st.open || {}, recent: (st.recent || []).slice(0, 300), notes: nt
      };
    },

    /* serverdagi nusxani mahalliysi bilan birlashtiradi */
    kmerge: function (R) {
      if (!R) return false;
      var st = {}, nt = [];
      try { st = JSON.parse(localStorage.getItem('lbState') || '{}') || {}; } catch (e) {}
      try { nt = JSON.parse(localStorage.getItem('lbNotes') || '[]') || []; } catch (e) {}
      st.prog = st.prog || {}; st.fav = st.fav || {}; st.tags = st.tags || {};
      st.open = st.open || {}; st.recent = st.recent || [];
      var ozgardi = false, id;

      /* Oʻqilgan joy. Faqat `ts` ni solishtirish yetmaydi: kitob ochilganda ilova
         `{ts}` yozuvini qoʻyadi, joyning oʻzi esa yoʻq — shunday boʻsh yozuv
         boshqa qurilmadagi haqiqiy joyni bosib ketardi. Shuning uchun avval
         «oʻqilganmi» deb qaraymiz, keyingina vaqtni solishtiramiz. */
      var oqildi = function (x) {
        return !!x && ((x.pct || 0) > 0 || (x.pg || 0) > 1 || (x.ch || 0) > 0 || (x.y || 0) > 0);
      };
      var rp = R.prog || {};
      for (id in rp) {
        var a = st.prog[id], b = rp[id];
        var qa = oqildi(a), qb = oqildi(b);
        if (!b) continue;
        if (!qa && qb) { st.prog[id] = b; ozgardi = true; }
        else if (qa && qb && (b.ts || 0) > (a.ts || 0)) { st.prog[id] = b; ozgardi = true; }
        else if (!a) { st.prog[id] = b; ozgardi = true; }
      }
      /* saralangan, teglar, ochilganlar: yetishmaganini qoʻshamiz */
      ['fav', 'tags', 'open'].forEach(function (k) {
        var r = R[k] || {};
        for (var i in r) if (!(i in st[k])) { st[k][i] = r[i]; ozgardi = true; }
      });
      /* yaqinda ochilganlar: ikkisining birlashmasi */
      var bor = {}, yangi = [];
      st.recent.concat(R.recent || []).forEach(function (x) {
        if (x && !bor[x]) { bor[x] = 1; yangi.push(x); }
      });
      if (yangi.length !== st.recent.length) { ozgardi = true; }
      st.recent = yangi.slice(0, 300);

      /* xatchoʻp, belgi va qaydlar: id boʻyicha birlashtiriladi */
      var ids = {};
      nt.forEach(function (n) { if (n && n.id) ids[n.id] = 1; });
      (R.notes || []).forEach(function (n) {
        if (n && n.id && !ids[n.id]) { nt.push(n); ids[n.id] = 1; ozgardi = true; }
      });
      nt.sort(function (a, b) { return (b.ts || 0) - (a.ts || 0); });

      if (!ozgardi) return false;
      try {
        localStorage.setItem('lbState', JSON.stringify(st));
        localStorage.setItem('lbNotes', JSON.stringify(nt));
      } catch (e) { return false; }
      /* xotiradagi nusxani ham yangilaymiz — qayta yuklash shart boʻlmasin */
      try { if (window.__o34 && window.__o34.stReload) window.__o34.stReload(); } catch (e) {}
      return true;
    },

    kpull: function () {
      var self = this;
      return fetch('/api/web/sync/' + self.KNOM, { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          if (!j || !j.bor || !j.data) return false;
          var R = null;
          try { R = JSON.parse(j.data); } catch (e) { return false; }
          return self.kmerge(R);
        })
        .catch(function () { return false; });
    },

    /* Yuborishdan OLDIN serverdagi nusxani olib birlashtiramiz. Busiz oxirgi
       yozgan qurilma yutardi: kitobni ochgan, lekin oʻqimagan qurilma boshqasining
       haqiqiy joyini bosib ketishi mumkin edi (11.18). */
    kpush: function () {
      var self = this;
      if (!self.yoqiq || self.kbusy) return;
      var p0 = self.kpack();
      if (!p0) return;
      var t0;
      try { t0 = JSON.stringify(p0); } catch (e) { return; }
      if (t0 === self.koxirgi) return;
      self.kbusy = true;
      self.kpull().then(function () {
        var p = self.kpack();
        var txt;
        try { txt = JSON.stringify(p); } catch (e) { self.kbusy = false; return; }
        if (!p || txt === self.koxirgi || txt.length > 8 * 1024 * 1024) {
          self.kbusy = false; return;
        }
        return fetch('/api/web/sync/' + self.KNOM, {
          method: 'PUT', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json' }, body: txt
        }).then(function (r) {
          self.kbusy = false;
          if (r.ok) self.koxirgi = txt;
        });
      }).catch(function () { self.kbusy = false; });
    },

    /* kirgan boʻlsa: avval olib kelamiz, soʻng oʻzimiznikini qoʻyamiz */
    boot: function () {
      var self = this;
      return fetch('/api/web/me', { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (m) {
          if (!m || !m.email) return;            /* mehmon — sinxron yoʻq */
          self.yoqiq = true;
          self.kpull().then(function () {
            setTimeout(function () { self.kpush(); }, 2000);
            /* oʻqilgan sahifa oʻzgarishini kuzatamiz */
            setInterval(function () { self.kpush(); }, 8000);
            document.addEventListener('visibilitychange', function () {
              if (document.visibilityState === 'hidden') self.kpush();
            });
          });
          return self.pull().then(function () {
            setTimeout(function () { self.push(); }, 1500);
          });
        })
        .catch(function () {});
    }
  };

  /* ——— 11.19.4: «Matn» kitoblar (Buferdan / Yozish) ———
     Ilova nat('libSaveText', sarlavha, matn) ni SINXRON chaqiradi va darhol kitob
     obyektini kutadi, shuning uchun serverga yuklab boʻlmaydi — matn brauzer
     xotirasida saqlanadi. uri «file:txt/<id>» koʻrinishida: ilovaning oʻz
     removeBook() si shunday uri'larni oʻchirishda libDeleteLocal ni chaqiradi. */
  var TXTB = {
    pre: 'ovz:txtb:',
    id: function (uri) {
      var u = String(uri || '');
      return u.indexOf('file:txt/') === 0 ? u.slice(9) : '';
    },
    get: function (uri) {
      var i = this.id(uri); if (!i) return null;
      try { return localStorage.getItem(this.pre + i); } catch (e) { return null; }
    },
    save: function (title, text) {
      var t = String(text == null ? '' : text);
      var i = 't' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
      try { localStorage.setItem(this.pre + i, t); } catch (e) { return ''; }
      var nom = String(title || 'matn').replace(/[\\/:*?"<>|]/g, ' ').trim().slice(0, 50) || 'matn';
      return JSON.stringify({
        id: 'txt_' + i, uri: 'file:txt/' + i, name: nom + '.txt', ext: 'txt',
        author: 'Matn', size: t.length, mod: Date.now(), added: Date.now()
      });
    },
    del: function (uri) {
      var i = this.id(uri); if (!i) return;
      try { localStorage.removeItem(this.pre + i); } catch (e) {}
    }
  };
  /* muqovalar — kitob roʻyxatidagi rasmlar */
  var CVB = {
    pre: 'ovz:cv:',
    get: function (id) { try { return localStorage.getItem(this.pre + id) || ''; } catch (e) { return ''; } },
    put: function (id, d) {
      var v = String(d || '');
      if (!v || v.length > 200000) return;            /* juda katta muqova saqlanmaydi */
      try { localStorage.setItem(this.pre + id, v); } catch (e) {}
    },
    clear: function () {
      try {
        var del = [], i, k;
        for (i = 0; i < localStorage.length; i++) { k = localStorage.key(i); if (k && k.indexOf(this.pre) === 0) del.push(k); }
        for (i = 0; i < del.length; i++) localStorage.removeItem(del[i]);
      } catch (e) {}
    },
    size: function () {
      var n = 0;
      try {
        for (var i = 0; i < localStorage.length; i++) {
          var k = localStorage.key(i);
          if (k && (k.indexOf(this.pre) === 0 || k.indexOf(TXTB.pre) === 0)) n += (localStorage.getItem(k) || '').length;
        }
      } catch (e) {}
      return n * 2;                                    /* UTF-16 */
    }
  };

  var LIBW = {
    cache: {},            /* uri → libParsed() uchun tayyor JSON */
    FMT: '.pdf,.epub,.djvu,.djv,.docx,.doc,.pptx,.ppt,.xlsx,.xls,.fb2,.txt,.md,.csv,.html,.htm',

    api: function (path, opt) {
      opt = opt || {};
      opt.credentials = 'same-origin';
      return fetch(path, opt).then(function (r) {
        if (r.ok) return r.json();
        return r.json().catch(function () { return {}; }).then(function (j) {
          throw new Error(j.detail || ('HTTP ' + r.status));
        });
      });
    },

    book: function (f) {
      var k = (f.kind || '').toUpperCase();
      /* 11.19.6: PDF hamisha sahifa koʻrinishida ochiladi.
         Avval baytlar xotiraga olinmaguncha 'txt' boʻlib turardi — shuning uchun
         endigina yuklangan PDF matn rejimida ochilar, APK dagidek sahifa
         koʻrinishi faqat sahifa qayta yuklangandan keyin paydo boʻlardi.
         Endi hajmi `big` ga yoziladi: `blok()` kerakli 512 KB ni Range soʻrovi
         bilan oladi, `prefetch()` esa kichik fayllarni fonda butunlay keshlaydi. */
      if ((f.kind || '') === 'pdf' && f.hajm > 0 && !LIBW.bytes['srv:' + f.id]) {
        LIBW.big['srv:' + f.id] = f.hajm;
      }
      return {
        id: 'srv_' + f.id,
        uri: 'srv:' + f.id,
        name: f.nom || 'kitob',
        ext: ((f.kind || '') === 'pdf' ? 'pdf' : 'txt'),
        author: k ? k + ' · serverda' : 'serverda',
        size: f.hajm || 0,
        mod: (f.sana || 0) * 1000,
        srv: 1
      };
    },

    /* Skanerlangan kitob: server fonda matnni tanib oladi (OCR). Har 10 soniyada
       holatni soʻraymiz, 6 daqiqagacha. Tayyor boʻlgach kutubxona yangilanadi. */
    ocrKuz: function (fid, nom) {
      var self = this, n = 0;
      fire('onLibNote', (nom || 'Kitob') + ' — skan aniqlandi, matn tanilmoqda…');
      var iv = setInterval(function () {
        n++;
        if (n > 36) { clearInterval(iv); return; }
        self.api('/api/web/lib').then(function (d) {
          var f = (d.royxat || []).filter(function (x) { return x.id === fid; })[0];
          if (!f) { clearInterval(iv); return; }
          if (f.tahlil === 1 && f.belgilar > 0) {
            clearInterval(iv);
            fire('onLibNote', (nom || 'Kitob') + ' — matn tayyor (' + f.belgilar + ' belgi). Katta kitobning qolgan sahifalari fonda tanilishda davom etadi.');
            self.sync(false);
          } else if (f.tahlil === -1) {
            clearInterval(iv);
            fire('onLibErr', (nom || 'Kitob') + ' — ' + (f.xato || 'matn tanilmadi'));
          }
        }).catch(function () {});
      }, 10000);
    },

    /* ——— PDF sahifa koʻrinishi uchun baytlar ———
       Ilovaning PDF oʻquvchisi N.libSize va N.libRange ni SINXRON chaqiradi,
       tarmoq esa hamisha asinxron. Shuning uchun kichik PDF fayllar fonda
       butunligicha xotiraga olinadi; shundan keyin ikkala chaqiruv ham
       xotiradan javob beradi.
       Katta fayllar (11.19): xotiraga sigʻmaydigan PDF boʻlaklab oʻqiladi —
       `rng()` serverdan kerakli 512 KB boʻlakni SINXRON soʻrov (Range) bilan oladi
       va oxirgi bir necha boʻlakni eslab qoladi. Shunda 25 MB dan katta kitob ham
       sahifa koʻrinishida ochiladi, xotira esa toʻlmaydi. */
    bytes: {},
    big: {},                     /* uri → hajm: boʻlaklab oʻqiladigan fayllar */
    blk: {},                     /* 'uri|n' → Uint8Array (512 KB boʻlak) */
    blkQ: [],                    /* eslab qolingan boʻlaklar navbati */
    BLK: 512 * 1024,
    BLKN: 24,                    /* eng koʻpi 24 boʻlak ≈ 12 MB */

    blok: function (uri, n) {
      var key = uri + '|' + n, b = this.blk[key];
      if (b) return b;
      var size = this.big[uri] || 0, a = n * this.BLK, e = Math.min(size, a + this.BLK) - 1;
      if (e < a) return null;
      try {
        var x = new XMLHttpRequest();
        x.open('GET', '/api/web/files/' + uri.slice(4), false);     /* sinxron */
        x.setRequestHeader('Range', 'bytes=' + a + '-' + e);
        x.overrideMimeType('text/plain; charset=x-user-defined');
        x.send(null);
        if (x.status !== 206 && x.status !== 200) return null;
        var t = x.responseText, off = (x.status === 200 ? a : 0);
        var len = Math.min(t.length - off, e - a + 1);
        if (len <= 0) return null;
        b = new Uint8Array(len);
        for (var i = 0; i < len; i++) b[i] = t.charCodeAt(off + i) & 0xff;
      } catch (er) { return null; }
      this.blk[key] = b; this.blkQ.push(key);
      while (this.blkQ.length > this.BLKN) delete this.blk[this.blkQ.shift()];
      return b;
    },

    /* Ochilgan katta kitobni fonda toʻliq olib qoʻyamiz: tayyor boʻlgach sahifalar
       xotiradan ochiladi va sinxron soʻrov kerak boʻlmaydi. Bir vaqtda faqat bitta
       katta kitob xotirada turadi; xotirasi kam qurilmada bu qadam oʻtkazib yuboriladi. */
    filling: '',
    fill: function (uri) {
      var self = this;
      if (self.filling || self.bytes[uri]) return;
      if ((self.big[uri] || 0) > self.MAXB * 2) return;   /* 50 MB dan katta — faqat boʻlaklab */
      var dm = navigator.deviceMemory;
      if (dm && dm < 4) return;
      self.filling = uri;
      fetch('/api/web/files/' + uri.slice(4), { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.arrayBuffer() : null; })
        .then(function (buf) {
          self.filling = '';
          if (!buf) return;
          var k;
          for (k in self.big) if (k !== uri && self.bytes[k]) delete self.bytes[k];
          self.bytes[uri] = new Uint8Array(buf);
          self.blkQ = self.blkQ.filter(function (q) {
            if (q.indexOf(uri + '|') === 0) { delete self.blk[q]; return false; }
            return true;
          });
        })
        .catch(function () { self.filling = ''; });
    },

    /* [a, e) oraligʻi — bir nechta boʻlakdan yigʻiladi */
    rng: function (uri, a, e) {
      this.fill(uri);
      var size = this.big[uri] || 0;
      a = Math.max(0, a | 0); e = Math.min(size, e | 0);
      if (e <= a) return '';
      var out = new Uint8Array(e - a), p = a;
      while (p < e) {
        var n = Math.floor(p / this.BLK), b = this.blok(uri, n);
        if (!b) return '';
        var o = p - n * this.BLK, k = Math.min(b.length - o, e - p);
        if (k <= 0) return '';
        out.set(b.subarray(o, o + k), p - a); p += k;
      }
      return this.b64(out);
    },
    MAXB: 25 * 1024 * 1024,      /* bitta fayl uchun chegara */
    MAXALL: 60 * 1024 * 1024,    /* jami xotira chegarasi */
    busy: false,

    used: function () {
      var n = 0, k;
      for (k in this.bytes) if (this.bytes[k]) n += this.bytes[k].length;
      return n;
    },

    b64: function (u8) {
      var out = '', CH = 0x8000;
      for (var i = 0; i < u8.length; i += CH) {
        out += String.fromCharCode.apply(null, u8.subarray(i, i + CH));
      }
      return btoa(out);
    },

    prefetch: function (rows) {
      var self = this;
      if (self.busy) return;
      var next = (rows || []).filter(function (f) {
        return (f.kind || '') === 'pdf' && f.hajm > 0 && f.hajm <= self.MAXB &&
          !self.bytes['srv:' + f.id];
      })[0];
      if (!next || self.used() + next.hajm > self.MAXALL) return;
      self.busy = true;
      fetch('/api/web/files/' + next.id, { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.arrayBuffer() : null; })
        .then(function (buf) {
          self.busy = false;
          if (!buf) return;
          self.bytes['srv:' + next.id] = new Uint8Array(buf);
          /* roʻyxatni qayta yuboramiz — endi bu kitob 'pdf' boʻlib ochiladi */
          self.sync(false);
        })
        .catch(function () { self.busy = false; });
    },

    /* serverdagi kutubxonani ilovaga koʻchiradi */
    sync: function (loud) {
      var self = this;
      return this.api('/api/web/lib').then(function (d) {
        (d.royxat || []).forEach(function (f) {
          if ((f.kind || '') === 'pdf' && f.hajm > self.MAXB) self.big['srv:' + f.id] = f.hajm;
        });
        var l = (d.royxat || []).map(function (f) { return self.book(f); });
        if (l.length) fire('onLibAdd', JSON.stringify(l));
        else if (loud) fire('onLibNote', 'Serverda kitob yoʻq');
        self.prefetch(d.royxat || []);
        return l.length;
      }).catch(function (e) {
        if (loud) fire('onLibErr', 'Kutubxonani olib boʻlmadi: ' + e.message);
      });
    },

    /* Kitob qoʻshishdan oldin: hisobga kirilganmi va joy bormi.
       Avval mehmon «Fayl tanlash» ni bosib, faylni tanlagandan keyingina
       «kirish kerak» degan tushunarsiz xato olardi. */
    /* Kim ekanimiz — KESHDA. Fayl tanlash oynasini `await` dan keyin ochib
       boʻlmaydi: brauzer uni foydalanuvchi bosishi bilan bogʻlaydi va tarmoq
       soʻrovidan keyin bloklaydi. 11.19.7 da shu sabab «Fayl tanlash» ham,
       «Papka qoʻshish» ham ochilmay qolgandi (Akmal, 27.12).
       Diqqat: serverda quota_mb = 0 «CHEKSIZ» degani (ega/admin), «joy yoʻq» emas. */
    me: null,
    meYangila: function () {
      var self = this;
      return fetch('/api/web/me', { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (m) { if (m) self.me = m; return m; })
        .catch(function () { return null; });
    },
    pick: function (papka) {
      var self = this;
      if (self.me && !self.me.kirgan) {           /* aniq bilamiz: mehmon */
        fire('onLibNeedLogin', '');
        fire('onLibErr', 'Kitob qoʻshish uchun hisobga kiring (Profil → Kirish)');
        self.meYangila();
        return;
      }
      self.pick2(papka);                          /* SINXRON — oyna ochiladi */
      self.meYangila();
    },
    pick2: function (papka) {
      var self = this;
      var inp = document.createElement('input');
      inp.type = 'file';
      inp.multiple = true;
      if (papka) { try { inp.webkitdirectory = true; inp.directory = true; } catch (e) {} }
      else inp.accept = this.FMT;
      inp.style.display = 'none';
      document.body.appendChild(inp);
      inp.onchange = function () {
        var files = [].slice.call(inp.files || []);
        document.body.removeChild(inp);
        if (papka) {
          var fmt = self.FMT.split(',');
          files = files.filter(function (f) {
            var n = (f.name || '').toLowerCase();
            return fmt.some(function (x) { return n.slice(-x.length) === x; });
          }).slice(0, 50);
          if (!files.length) { fire('onLibErr', 'Papkada oʻqiladigan kitob topilmadi'); return; }
        }
        if (!files.length) return;
        fire('onLibNote', files.length > 1
          ? files.length + ' ta fayl yuklanmoqda…' : 'Yuklanmoqda…');
        var books = [], xato = [];
        var step = function () {
          if (!files.length) {
            if (books.length) fire('onLibAdd', JSON.stringify(books));
            if (xato.length) fire('onLibErr', xato[0]);
            /* yangi PDF larni fonda xotiraga olish uchun (11.18) */
            if (books.length) self.sync(false);
            return;
          }
          var f = files.shift();
          fetch('/api/web/files?nom=' + encodeURIComponent(f.name) +
                '&turi=' + encodeURIComponent(f.type || ''), {
            method: 'POST', credentials: 'same-origin', body: f
          }).then(function (r) {
            if (r.ok) return r.json();
            return r.json().catch(function () { return {}; }).then(function (j) {
              throw new Error(j.detail || ('HTTP ' + r.status));
            });
          }).then(function (j) {
            var fid = j.fayl.id;
            return self.api('/api/web/lib/parse/' + fid, { method: 'POST' })
              .then(function (pj) {
                var f = pj.fayl || {};
                books.push(self.book({ id: fid, nom: j.fayl.nom, hajm: j.fayl.hajm,
                                       sana: j.fayl.sana, kind: f.kind }));
                /* skan: matn fonda tanib olinmoqda — tayyor boʻlgach xabar beramiz */
                if (f.ocr) { self.ocrKuz(fid, j.fayl.nom); }
              });
          }).catch(function (e) {
            xato.push(f.name + ' — ' + e.message);
          }).then(step);
        };
        step();
      };
      inp.click();
    },

    /* matnni serverdan boʻlaklab olib, boblarga ajratadi */
    parse: function (uri, name, req) {
      var self = this;
      var loc = TXTB.get(uri);                         /* brauzerda saqlangan matn kitob */
      if (loc != null) {
        if (!this.cache[uri]) this.cache[uri] = JSON.stringify({ chapters: this.chapters(loc, name) });
        fire('onLibParsed', req, 'ok', '');
        return;
      }
      var fid = String(uri || '').indexOf('srv:') === 0 ? String(uri).slice(4) : '';
      if (!fid) { fire('onLibParsed', req, 'err', 'Bu kitob serverda emas'); return; }
      if (this.cache[uri]) { fire('onLibParsed', req, 'ok', ''); return; }
      var all = '';
      var pull = function (dan) {
        return self.api('/api/web/lib/text/' + fid + '?dan=' + dan + '&gacha=' + (dan + 200000))
          .then(function (d) {
            all += d.matn || '';
            if (!d.tugadi && (d.matn || '').length && all.length < 4000000) {
              return pull(dan + (d.matn || '').length);
            }
          });
      };
      pull(0).then(function () {
        self.cache[uri] = JSON.stringify({ chapters: self.chapters(all, name) });
        fire('onLibParsed', req, 'ok', '');
      }).catch(function (e) {
        fire('onLibParsed', req, 'err', e.message);
      });
    },

    /* matnni ~6000 belgidan iborat boblarga boʻladi (xatboshi chegarasida) */
    chapters: function (txt, name) {
      var esc = function (s) {
        return String(s).replace(/[&<>]/g, function (c) {
          return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c];
        });
      };
      var paras = String(txt || '').split(/\n{2,}/);
      var out = [], cur = [], len = 0;
      var push = function () {
        if (!cur.length) return;
        var head = (cur[0] || '').trim().slice(0, 60);
        out.push({
          t: head || ('Bob ' + (out.length + 1)),
          h: cur.map(function (p) { return '<p>' + esc(p.trim()) + '</p>'; }).join('')
        });
        cur = []; len = 0;
      };
      paras.forEach(function (p) {
        if (!p.trim()) return;
        cur.push(p); len += p.length;
        if (len > 6000) push();
      });
      push();
      if (!out.length) out.push({ t: name || 'Matn', h: '<p></p>' });
      return out;
    }
  };

  var W = {
    /* ——— ishlaydi ——— */
    isOnline: function () { return navigator.onLine !== false; },
    isDark: function () { try { return matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; } },
    copy: function (s) { try { navigator.clipboard.writeText(String(s == null ? '' : s)); } catch (e) {} },
    paste: function () { return ''; },               /* clipboard o'qish asinxron — keyinroq */
    share: function (s) { try { if (navigator.share) navigator.share({ text: String(s == null ? '' : s) }); else W.copy(s); } catch (e) {} },
    shareB64: function (name, b64, mime) { return dl(name, b2blob(b64, mime)); },
    openUrl: function (u) { try { window.open(String(u), '_blank', 'noopener'); } catch (e) {} },
    openPlay: function () { W.openUrl('https://play.google.com/store/apps/details?id=' + (P.package || 'uz.ovoza')); },
    webOpen: function (u) { W.openUrl(u); },
    webClose: function () {},
    vibrate: function (ms) { try { navigator.vibrate(Number(ms) || 30); } catch (e) {} },
    load: function (k) { var v = ls(k); return v == null ? '' : v; },
    save: function (k, v) { try { localStorage.setItem('ovz:' + k, String(v == null ? '' : v)); return true; } catch (e) { return false; } },
    appVersion: function () { return String(P.version || '11.15.0-web'); },
    appCode: function () { return String(P.code || '0'); },
    appChannel: function () { return 'web'; },
    appPackage: function () { return String(P.package || 'uz.ovoza'); },
    appMode: function (m) { if (m != null) W.save('mode', m); },
    appModeGet: function () { return W.load('mode') || 'pro'; },
    /* 11.19.2: ilova assetlari (katta lugʻat lx_*.json, lxe_*.json va b.) — brauzerda ular
       sahifa yonida (/app/) turadi. Ilova javobni DARHOL kutadi (sinxron), shuning uchun XHR
       sinxron; fayllar kichik (7–30 KB) va bir marta oʻqilib keshlanadi. 404 → boʻsh satr. */
    asset: function (name) {
      var n = String(name == null ? '' : name);
      if (!n) return '';
      if (Object.prototype.hasOwnProperty.call(ASSET, n)) return ASSET[n];
      var t = '';
      try {
        var x = new XMLHttpRequest();
        x.open('GET', new URL(n, location.href).href, false);
        x.send(null);
        if (x.status >= 200 && x.status < 300) t = x.responseText || '';
      } catch (e) {}
      ASSET[n] = t;
      return t;
    },
    exportFile: function (name, text, mime) { return dl(name, new Blob([String(text == null ? '' : text)], { type: mime || 'text/plain;charset=utf-8' })); },
    saveB64: function (name, b64, mime) { return dl(name, b2blob(b64, mime)); },
    download: function (url) { W.openUrl(url); },
    notifAllowed: function () { try { return Notification.permission === 'granted'; } catch (e) { return false; } },
    setUiLang: function () {},
    setStatusColor: function () {},
    sysSettings: function () { miss('sysSettings'); },
    openTtsSettings: function () { miss('openTtsSettings'); },
    /* TTS: o'zbekcha — serverdagi Ovoza ovozlari (base/fem/male); rus va ingliz — brauzer ovozi */
    speak: function (text, lang) {
      var L = String(lang || 'uz').slice(0, 2), t = String(text == null ? '' : text);
      srvSpeak(t, (L === 'ru' || L === 'en') ? L : 'uz');
    },
    speakNow: function (t, l, r) { if (r) W.setRate(r); W.speak(t, l); },
    stopSpeak: function () {
      var bor = !!TTS.au;
      try { bor = bor || speechSynthesis.speaking || speechSynthesis.pending; } catch (e) {}
      try { speechSynthesis.cancel(); } catch (e) {}
      try { if (TTS.au) { TTS.au.pause(); TTS.au.src = ''; TTS.au = null; } } catch (e) {}
      TTS.gen++;
      if (bor) ttsFire('done');          /* tugma «tinglash» holatiga qaytsin */
    },
    setRate: function (r) { TTS.rate = Math.max(0.5, Math.min(2, parseFloat(r) || 1)); },

    /* o'qish rejimi: gaplarni ketma-ket o'qiydi, App.onRead('idx'|'done'|'error'|'engine') */
    readStart: function (json, lang, from) {
      var list;
      try { list = JSON.parse(String(json || '[]')); } catch (e) { list = []; }
      if (!list.length) { readStop(); fire('onRead', 'done', ''); return; }
      read(list, String(lang || 'uz'), Math.max(0, parseInt(from, 10) || 0));
    },
    readStop: function () { readStop(); },

    /* o'zbekcha ovozni tanlash: base — bazaviy, fem — ayol, male — erkak (serverda, yuklab olish shart emas) */
    uzOfflineModel: function () { return TTS.voice; },
    setUzOfflineModel: function (v) {
      v = String(v || '');
      if (TTS.have.indexOf(v) >= 0) { TTS.voice = v; try { localStorage.setItem('ovz:uzvoice', v); } catch (e) {} }
    },
    /* server API: N.api(id, yoʻl, json) → App.onApi(id, javob) — ilovadagi bilan bir xil shartnoma */
    api: function (id, path, json) {
      var p = String(path || '');
      if (p.indexOf('/api/') === 0) p = p.slice(4);
      if (p.charAt(0) !== '/') p = '/' + p;
      var o = {};
      if (json) { o.method = 'POST'; o.headers = { 'Content-Type': 'application/json' }; o.body = json; }
      fetch('/api' + p, o)
        .then(function (r) { return r.text(); })
        .then(function (t) { fire('onApi', String(id), t || ''); })
        .catch(function () { fire('onApi', String(id), ''); });
    },
    /* qurilma belgisi — brauzerda bir marta yasaladi va saqlanadi (serverdagi shart: 16–64 belgi) */
    apiDevice: function () {
      var v = '';
      try { v = localStorage.getItem('ovz:dev') || ''; } catch (e) {}
      if (!/^[A-Za-z0-9-]{16,64}$/.test(v)) {
        try { v = (crypto && crypto.randomUUID) ? crypto.randomUUID() : ''; } catch (e) { v = ''; }
        if (!v) v = 'w' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 12) +
                    '-' + Math.random().toString(36).slice(2, 12);
        try { localStorage.setItem('ovz:dev', v); } catch (e) {}
      }
      return v;
    },
    googleClient: function (c) { GCL = String(c || ''); },
    /* Google bilan kirish: brauzerda Google Identity Services, natija App.onApi(id, …) ga */
    googleSignIn: function (id) {
      var sent = false;
      var done = function (res) { if (sent) return; sent = true; closeBtn(); fire('onApi', String(id), JSON.stringify(res)); };
      /* One Tap chiqmasa — haqiqiy Google tugmasi ko'rsatiladi (brauzerda ishonchliroq yo'l) */
      var box = null;
      function closeBtn() { try { if (box && box.parentNode) box.parentNode.removeChild(box); } catch (e) {} box = null; }
      function showBtn() {
        if (box) return;
        box = document.createElement('div');
        box.setAttribute('style', 'position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;' +
          'justify-content:center;background:rgba(0,0,0,.55)');
        var card = document.createElement('div');
        card.setAttribute('style', 'background:#fff;color:#111;border-radius:16px;padding:22px 20px;max-width:320px;' +
          'text-align:center;font:15px/1.45 system-ui,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.35)');
        var h = document.createElement('div');
        h.textContent = 'Google hisobi bilan kirish';
        h.setAttribute('style', 'font-weight:600;margin-bottom:14px');
        var slot = document.createElement('div');
        slot.setAttribute('style', 'display:flex;justify-content:center');
        var no = document.createElement('button');
        no.type = 'button'; no.textContent = 'Bekor qilish';
        no.setAttribute('style', 'margin-top:14px;border:0;background:none;color:#555;font:inherit;cursor:pointer');
        no.onclick = function () { done({ ok: false, err: 'cancel' }); };
        card.appendChild(h); card.appendChild(slot); card.appendChild(no);
        box.appendChild(card); document.body.appendChild(box);
        try { google.accounts.id.renderButton(slot, { type: 'standard', theme: 'outline', size: 'large', text: 'signin_with' }); } catch (e) {}
      }
      clientId().then(function () {
      if (!GCL) { done({ ok: false, err: 'na' }); return; }
      gisLoad().then(function () {
        try {
          google.accounts.id.initialize({
            client_id: GCL,
            auto_select: false,
            cancel_on_tap_outside: true,
            callback: function (resp) {
              var t = resp && resp.credential;
              if (!t) { done({ ok: false, err: 'nocred' }); return; }
              var pay = {};
              try {
                pay = JSON.parse(decodeURIComponent(escape(atob(
                  t.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))));
              } catch (e) {}
              done({ ok: true, idToken: t, email: pay.email || '', name: pay.name || '' });
            }
          });
          google.accounts.id.prompt(function (n) {
            try {
              if (n && ((n.isNotDisplayed && n.isNotDisplayed()) || (n.isSkippedMoment && n.isSkippedMoment())))
                showBtn();
            } catch (e) {}
          });
        } catch (e) { done({ ok: false, err: 'gx' }); }
      }).catch(function () { done({ ok: false, err: 'na' }); });
      });
    },

    uzVoiceReady: function (v) { return TTS.have.indexOf(String(v || '')) >= 0; },
    /* ovoz tanlash: ilovadagi «Ovoza ovozlari» oynasi veb'da ham shu orqali ishlaydi */
    ovozaVoices: function () {
      var l = TTS.list.length ? TTS.list : TTS.have.map(function (id) { return { id: id, nom: id }; });
      return JSON.stringify(l.map(function (o) { return { id: o.id, nom: o.nom || o.id }; }));
    },
    ovozaVoice: function () { return TTS.voice; },
    setOvozaVoice: function (v) { W.setUzOfflineModel(v); },
    ttsUzEngine: function () { return 'ovoza'; },
    setTtsUzEngine: function () {},
    ttsMode: function () { return 'online'; },
    setTtsMode: function () {},
    ttsOnlineNow: function () { try { return navigator.onLine !== false; } catch (e) { return true; } },
    uzVoiceInfo: function () { return '0'; },               /* serverda turadi — yuklab olinmaydi */
    uzVoiceDownload: function (v) { fire('onUzVoice', String(v || ''), 'done'); },
    uzVoiceDelete: function () {},
    uzTtsReady: function () { return TTS.have.length > 0; },
    uzQuality: function () { return 'hq'; },
    setUzQuality: function () {},

    /* ——— diktovka: mikrofon → server (2-bosqich) ——————————————————————————— */
    hasModel: function () { return true; },          /* server tanlaydi, qurilmaga model kerak emas */
    asrInfo: function () { return JSON.stringify({ engine: 'srv', web: true, device: false, qolgan: ASRqolgan }); },
    noiseSup: function () { return true; },
    setNoiseSup: function () {},
    dictBg: function () { return false; },
    setDictBg: function () {},
    setDictRec: function () {},
    micLevel: function () { return REClvl; },
    start: function (lang, offline) {
      if (RECon) return;
      RECon = true; REClang = String(lang || 'uz').slice(0, 2);
      SEGgen++; SEGq = []; SEGgot = false; SEGfin = false; ASRogoh = 0;
      VADfloor = 0; VADring = []; VADri = 0;
      /* 11.19.2: «tinglanmoqda» holati mikrofon HAQIQATAN ochilgandan keyin beriladi.
         Avval u getUserMedia'dan oldin qoʻyilardi: brauzer ruxsat soʻrab turganda ham
         ilova «yozilmoqda» deb koʻrsatar, foydalanuvchi gapirar, lekin hech narsa yozilmasdi.
         Ruxsat oynasi javobsiz qolsa Promise umuman hal boʻlmaydi — shuning uchun kutish chegarasi. */
      state('thinking');
      var tmr = setTimeout(function () {
        if (!RECon || RECmr) return;
        RECon = false; freeMic(); state('idle');
        toast('Mikrofon ochilmadi — brauzer ruxsatini tekshiring');
      }, 20000);
      navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, noiseSuppression: true, echoCancellation: true } })
        .then(function (st) {
          clearTimeout(tmr);
          if (!RECon) { try { st.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {} return; }
          RECstream = st;
          try {
            var AC = window.AudioContext || window.webkitAudioContext;
            RECctx = new AC(); var src = RECctx.createMediaStreamSource(st);
            RECan = RECctx.createAnalyser(); RECan.fftSize = 512; src.connect(RECan);
            RECtick = setInterval(level, 100);
          } catch (e) {}
          RECmr = mkRec(st);
          RECmr.start(400);
          vadReset();
          /* 'online' — ilova yozuv ustidagi yorliqda «onlayn» deb koʻrsatadi.
             Vebda tanish hamisha serverda, shuning uchun «oflayn» notoʻgʻri edi. */
          state('listening', 'online');       /* mikrofon ochildi — endi haqiqatan yozilmoqda */
        })
        .catch(function (e) {
          clearTimeout(tmr);
          RECon = false; freeMic(); state('idle');
          toast(e && e.name === 'NotAllowedError' ? 'Mikrofonga ruxsat berilmadi' : 'Mikrofon ochilmadi');
        });
    },
    stop: function () {
      if (!RECon) return;
      RECon = false; state('thinking');
      SEGfin = true;
      var mr = RECmr; RECmr = null;
      try {
        if (mr && mr.state !== 'inactive') mr.stop();
        else { freeMic(); if (!SEGbusy && !SEGq.length) segEnd(); }
      } catch (e) { freeMic(); if (!SEGbusy && !SEGq.length) segEnd(); }
    },


    /* ——— 11.19.7: Audiolar (ilova kutgan 18 ta chaqiruv) ——— */
  auList: function () {
    return JSON.stringify(AUD.recs.map(function (r) {
      /* ilova roʻyxatda `created` (ms) va `lang` ni kutadi — ularsiz sana 1970 boʻlib chiqardi */
      return { id: r.id, title: r.title, text: r.text, dur: r.dur, lang: r.lang,
               created: r.created, date: r.created, src: r.src || 'doc' };
    }));
  },
  auMeta: function (id) {
    var r = AUD.find(id);
    return r ? JSON.stringify({ id: r.id, title: r.title, text: r.text, dur: r.dur,
                                lang: r.lang, segments: r.segments || [], date: r.created }) : '{}';
  },
  auOpen: function (id) {
    var r = AUD.find(id);
    if (!r) return false;
    if (!(r.parts > 0)) {                 /* boshqa qurilmada yasalgan — ovozi bu yerda yoʻq */
      if (r.text) { AUD.rebuild(r); return true; }
      fire('onAuErr', 'Yozuv matni yoʻq'); return false;
    }
    try { if (AUD.el) AUD.el.pause(); } catch (e) {}
    AUD.cur = r; AUD.idx = 0; AUD.base = 0; AUD.want = false;
    AUD.blobs = []; AUD.freeUrls();
    AUD.getBlobs(r).then(function (bs) {
      if (AUD.cur !== r) return;
      AUD.blobs = bs;
      AUD.goPart(0, 0);
    });
    return true;
  },
  auPlay: function () {
    AUD.want = true;
    var a = AUD.el;
    if (!a || !a.src) { if (AUD.blobs.length) AUD.goPart(AUD.idx, 0); return; }
    a.playbackRate = AUD.sp;
    a.play().catch(function () {});
  },
  auPause: function () { AUD.want = false; try { AUD.el && AUD.el.pause(); } catch (e) {} },
  auStop: function () {
    AUD.want = false;
    try { if (AUD.el) { AUD.el.pause(); AUD.el.removeAttribute('src'); AUD.el.load(); } } catch (e) {}
    AUD.freeUrls(); AUD.cur = null; AUD.blobs = []; AUD.idx = 0; AUD.base = 0;
  },
  auSeek: function (ms) {
    var r = AUD.cur; if (!r) return;
    var t = Math.max(0, Math.min(r.dur || 0, parseInt(ms, 10) || 0));
    var d = r.durs || [], acc = 0, i = 0;
    for (i = 0; i < d.length; i++) { if (t < acc + (d[i] || 0)) break; acc += d[i] || 0; }
    if (i >= d.length) { i = Math.max(0, d.length - 1); acc = AUD.upto(i); }
    if (i === AUD.idx && AUD.el && AUD.el.src) {
      try { AUD.el.currentTime = (t - acc) / 1000; } catch (e) {}
      if (AUD.want) AUD.el.play().catch(function () {});
    } else AUD.goPart(i, t - acc);
  },
  auSpeed: function (x) {
    AUD.sp = Math.max(0.5, Math.min(3, parseFloat(x) || 1));
    try { if (AUD.el) AUD.el.playbackRate = AUD.sp; } catch (e) {}
  },
  auLoop: function (on) { AUD.loop = !!on; },
  auState: function () {
    var r = AUD.cur, a = AUD.el;
    return JSON.stringify({
      playing: !!(a && !a.paused && !a.ended && AUD.want),
      pos: r ? AUD.pos() : 0, dur: r ? (r.dur || 0) : 0, id: r ? r.id : ''
    });
  },
  auTitle: function (t) { W.playMeta(t || 'Ovoza', ''); },
  auRename: function (id, t) {
    var r = AUD.find(id); if (!r) return false;
    r.title = String(t || '').slice(0, 120); AUD.put(r); AUD.syncPush(); return true;
  },
  auDelete: function (id) {
    if (!AUD.find(id)) return false;
    if (AUD.cur && AUD.cur.id === id) W.auStop();
    AUD.del(id);
    AUD.ochirilgan.push({ id: id, t: Date.now() });
    AUD.syncPush();
    return true;
  },
  auEditSeg: function (id, i, text) {
    var r = AUD.find(id); if (!r || !r.segments || !r.segments[i]) return false;
    r.segments[i].text = String(text || '');
    r.text = r.segments.map(function (s) { return s.text; }).join(' ');
    AUD.put(r); return true;
  },
  auShare: function (id) {
    var r = AUD.find(id); if (!r) return;
    AUD.getBlobs(r).then(function (bs) {
      var ok = bs.filter(Boolean);
      if (!ok.length) { toast('Audio topilmadi'); return;}
      var nom = (r.title || 'ovoza').replace(/[\\/:*?"<>|]/g, ' ').slice(0, 60) + '.mp3';
      dl(nom, new Blob(ok, { type: 'audio/mpeg' }));
    });
  },
  /* hujjatdan MP3: gaplar ketma-ket sintez qilinadi, jarayon onAuProg bilan koʻrsatiladi */
  auSynth: function (title, lang, partsJson, rate) {
    var parts;
    try { parts = JSON.parse(partsJson || '[]'); } catch (e) { parts = []; }
    parts = (parts || []).map(function (x) {
      return String((x && (x.text || x.t)) || x || '').trim();
    }).filter(auOqilar);
    if (!parts.length) { fire('onAuErr', 'Oʻqiladigan matn yoʻq'); return; }
    if (AUD.synth) { fire('onAuErr', 'Avvalgi sintez tugamadi'); return; }
    var job = { stop: false, keep: false };
    AUD.synth = job;
    var id = 'a' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    var segs = [], durs = [], t = 0, i = 0, n = parts.length;
    var step = function () {
      if (job.stop && !job.keep) { AUD.synth = null; fire('onAuErr', 'Bekor qilindi'); return; }
      if (i >= n || (job.stop && job.keep)) {
        AUD.synth = null;
        if (!durs.length) { fire('onAuErr', 'Ovoz yasab boʻlmadi'); return; }
        var rec = { id: id, title: String(title || 'Audio').slice(0, 120),
                    text: segs.map(function (s) { return s.text; }).join(' '),
                    lang: String(lang || 'uz').slice(0, 2), rate: rate || 1,
                    dur: t, durs: durs, parts: durs.length, segments: segs,
                    created: Date.now(), src: 'doc' };
        AUD.recs.unshift(rec);
        AUD.put(rec).then(function () { fire('onAuSaved', id, 'doc'); AUD.syncPush(); });
        return;
      }
      fire('onAuProg', i, n);
      auTts(parts[i], lang, rate)
        .then(function (b) { return auDur(b).then(function (ms) { return { b: b, ms: ms }; }); })
        .then(function (x) {
          var ms = x.ms || Math.max(900, parts[i].length * 65);   /* oʻlchab boʻlmasa — taxmin */
          segs.push({ t0: t, t1: t + ms, text: parts[i] });
          durs.push(ms); t += ms;
          return AUD.putBlob(id + '|' + (durs.length - 1), x.b);
        })
        .then(function () { i++; step(); })
        .catch(function (e) {
          if (e && e.kod === 422) { i++; step(); return; }   /* oʻqiladigan soʻz yoʻq — oʻtkazamiz */
          AUD.synth = null;
          fire('onAuErr', 'Ovoz xizmati javob bermadi');
        });
    };
    step();
  },
  /* Qoʻlda sinxronlash: serverdan olib keladi, soʻng oʻzinikini yuboradi.
     Qaytaradi: Promise<bool> — serverdan maʼlumot kelgan-kelmagani. */
  auSync: function () {
    return AUD.syncPull().then(function (b) { AUD.syncPush(); return b; });
  },
  auSynthCancel: function () { if (AUD.synth) AUD.synth.stop = true; },
  auSynthStopKeep: function () { if (AUD.synth) { AUD.synth.stop = true; AUD.synth.keep = true; } },
  /* ——— hali ko'chirilmagan ——— */
  aiAsk: function(){ miss('aiAsk'); },
  aiKeyInfo: function(){ miss('aiKeyInfo'); return '{}'; },
  aiKeySet: function(){ miss('aiKeySet'); },
  aiModel: function(){ miss('aiModel'); return ''; },
  aiModelSet: function(){ miss('aiModelSet'); },
  asrDeviceDownload: function(){ miss('asrDeviceDownload'); return false; },
  asrSet: function(){ miss('asrSet'); },
  assetB64: function(){ miss('assetB64'); return ''; },
  backupChanged: function () { SYNC.kech(); },
  calAddAccount: function(){ miss('calAddAccount'); },
  calAsk: function(){ miss('calAsk'); },
  calDelete: function(){ miss('calDelete'); return false; },
  calEvents: function(){ miss('calEvents'); return '[]'; },
  calList: function(){ miss('calList'); return '[]'; },
  calOpen: function(){ miss('calOpen'); },
  calPerm: function(){ miss('calPerm'); return false; },
  calRemind: function(){ miss('calRemind'); return 0; },
  calSave: function(){ miss('calSave'); return 0; },
  calSync: function(){ miss('calSync'); },
  cancelTr: function(){ miss('cancelTr'); },
  cfgRefresh: function(){ miss('cfgRefresh'); },
  clearCrashLog: function(){ miss('clearCrashLog'); },
  crashLog: function(){ miss('crashLog'); return '[]'; },
  deleteModel: function(){ miss('deleteModel'); return false; },
  diag: function(){ miss('diag'); return '{}'; },
  hasMt: function () { return MT.ok !== false; },
  importFile: function(){ miss('importFile'); },
  /* ——— 11.19.4: ilova kutgan, lekin vebda yoʻq boʻlgan funksiyalar ——— */
  libSaveText: function (title, text) { return TXTB.save(title, text); },
  libDeleteLocal: function (uri) { TXTB.del(uri); },
  libCoverGet: function (id) { return CVB.get(id); },
  libCoverPut: function (id, d) { CVB.put(id, d); },
  libCacheSize: function () { return CVB.size(); },
  libClearCache: function () { CVB.clear(); try { LIBW.cache = {}; } catch (e) {} },
  libFolders: function () { return '[]'; },            /* brauzerda papka ulanmaydi */
  libRemoveFolder: function () {},
  libRes: function () { return ''; },                  /* epub ichidagi rasm — vebda yoʻq */
  libPendingView: function () { return ''; },
  libOpenExternal: function (uri, mime) {
    var u = String(uri || '');
    if (u.indexOf('srv:') === 0) u = '/api/web/lib/file/' + u.slice(4);
    if (!u || u.indexOf('file:txt/') === 0) { toast('Bu matn faqat shu yerda saqlangan'); return; }
    try { window.open(u, '_blank', 'noopener'); } catch (e) {}
  },
  /* tizim pleyeri va qulflangan ekrandagi yozuv */
  playMeta: function (title, sub) {
    try {
      if (!navigator.mediaSession || !window.MediaMetadata) return;
      navigator.mediaSession.metadata = new MediaMetadata({
        title: String(title || 'Ovoza'), artist: String(sub || ''), album: 'Ovoza'
      });
    } catch (e) {}
  },
  uzWarm: function () {},                              /* serverda sintez — isitish shart emas */
  noticesConfig: function () {},                       /* fon bildirishnomalari — vebda yoʻq */
  lumoState: function () { return 'null'; },           /* oflayn ovoz modeli — faqat ilovada */
  lumoDownload: function () { toast('Oflayn ovoz modeli faqat Android ilovasida'); },
  lumoDelete: function () {},
  libConvert: function () { toast('DjVu ni PDF ga oʻgirish hozircha faqat Android ilovasida'); },
  /* katalogdan kitobni yuklab olish: server havoladan olib, hisobga saqlaydi */
  libDownload: function (url, nom, id) {
    fetch('/api/web/import', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      /* Google Drive / OneDrive havolasi serverda toʻgʻridan-toʻgʻri yuklash
         manziliga oʻgiriladi (netget.check) — shuning uchun «ochiq» rejim
         faqat boshqa saytlar (OPDS kataloglari) uchun qoʻyiladi. */
      body: JSON.stringify({
        havola: String(url || ''),
        ochiq: /^https:\/\/(drive\.google\.com|docs\.google\.com|drive\.usercontent\.google\.com|1drv\.ms|onedrive\.live\.com|api\.onedrive\.com|[^/]+\.sharepoint\.(com|cn)|[^/]+\.files\.1drv\.com)\//i.test(String(url || '')) ? 0 : 1
      })
    })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) {
          if (!r.ok) throw new Error(j.detail || ('HTTP ' + r.status));
          return j;
        });
      })
      .then(function (j) {
        var f = j.fayl || {}, t = j.tahlil || {};
        var b = LIBW.book({ id: f.id, nom: nom || f.nom, hajm: f.hajm, sana: f.sana, kind: t.kind });
        fire('onLibDl', id, 'ok', JSON.stringify(b));
        LIBW.sync(false);
      })
      .catch(function (e) {
        var m = String((e && e.message) || e);
        if (/kirish kerak|HTTP 401/.test(m)) m = 'Kitob yuklab olish uchun hisobga kiring';
        fire('onLibDl', id, 'err', m);
      });
  },
  /* OPDS kataloglari: brauzer boshqa saytni CORS tufayli oʻqiy olmaydi —
     soʻrov server vositachisidan oʻtadi (/api/web/net, SSRF tekshiruvi bilan). */
  libHttp: function (url, id) {
    fetch('/api/web/net?url=' + encodeURIComponent(String(url || '')), { credentials: 'same-origin' })
      .then(function (r) {
        return r.json().catch(function () { return {}; })
          .then(function (j) { return { st: r.status, j: j }; });
      })
      .then(function (x) {
        var j = x.j || {};
        if (j.ok) fire('onLibHttp', id, 200, j.text || '', j.url || url);
        else fire('onLibHttp', id, x.st === 200 ? 0 : x.st, '', url);
      })
      .catch(function () { fire('onLibHttp', id, 0, '', url); });
  },
  /* ——— 11.18: Kutubxona serverda ———————————————————————————————————
     Telefonda kitobni Java ochadi; brauzerda esa fayl serverga yuklanadi,
     matni u yerda ajratiladi (PDF, EPUB, DOCX, DJVU, PPT(X), XLS(X), DOC…),
     ilova esa shu matnni oʻqiydi. Shuning uchun kitob bir marta yuklanadi va
     istalgan qurilmada ochiladi. `ext:'txt'` — oʻquvchi matn rejimida ishlasin. */
  libParse: function(uri, name, req){ LIBW.parse(uri, name, req); },
  libParsed: function(uri){ return LIBW.cache[uri] || '{}'; },
  libPick: function(){ LIBW.pick(); },
  libPickFolder: function(){ LIBW.pick(true); },
  libRange: function (uri, a, e) {
    var b = LIBW.bytes[uri];
    if (!b) return LIBW.big[uri] ? LIBW.rng(uri, a, e) : '';
    a = Math.max(0, a | 0); e = Math.min(b.length, e | 0);
    return e > a ? LIBW.b64(b.subarray(a, e)) : '';
  },
  libRescan: function(){ LIBW.sync(true); },
  libSize: function (uri) { var b = LIBW.bytes[uri]; return b ? b.length : (LIBW.big[uri] || 0); },
  noteRemind: function(){ miss('noteRemind'); },
  noteReminders: function(){ miss('noteReminders'); return '[]'; },
  noticesSeen: function(){ miss('noticesSeen'); },
  ocrAvail: function(){ miss('ocrAvail'); return false; },
  ocrDownload: function(){ miss('ocrDownload'); },
  ocrLangs: function(){ miss('ocrLangs'); return '[]'; },
  ocrRun: function(){ miss('ocrRun'); },
  /* 11.19.2: Play Asset Delivery brauzerda yoʻq — katta lugʻat sahifa yonida (asset() oʻqiydi),
     shuning uchun paket «tayyor»: aks holda ext90 «Katta lugʻat yuklanmoqda — 0%» bannerini osib qoʻyardi. */
  padState: function () { return '{"s":"ready"}'; },
  padFetch: function () {},
  pickDoc: function(){ miss('pickDoc'); },
  playEnd: function(){ miss('playEnd'); },
  proBuy: function(){ miss('proBuy'); },
  proConfig: function(){ miss('proConfig'); return ''; },
  proInit: function(){ miss('proInit'); },
  proManage: function(){ miss('proManage'); },
  proRedeem: function(){ miss('proRedeem'); },
  proRestore: function(){ miss('proRestore'); },
  proState: function(){ miss('proState'); return '{}'; },
  qPick: function(){ miss('qPick'); },
  secAuth: function(){ miss('secAuth'); },
  secAvail: function(){ miss('secAvail'); return 0; },
  secHas: function(){ miss('secHas'); return false; },
  secStore: function(){ miss('secStore'); },
  setNotifChannel: function(){ miss('setNotifChannel'); },
  setPauseScale: function(){ miss('setPauseScale'); },
  setReminder: function(){ miss('setReminder'); },
  setReminderText: function(){ miss('setReminderText'); },
  setTtsVoice: function(){ miss('setTtsVoice'); },
  setWidget: function(){ miss('setWidget'); },
  shareToApp: function(){ miss('shareToApp'); return false; },
  shareUri: function(){ miss('shareUri'); },
  sleepLeft: function(){ miss('sleepLeft'); return 0; },
  sleepTimer: function(){ miss('sleepTimer'); },
  startScreen: function(){ miss('startScreen'); return ''; },
  storageInfo: function(){ miss('storageInfo'); return '{}'; },
  sttRefine: function(){ miss('sttRefine'); },
  syncName: function(){ miss('syncName'); return ''; },
  syncOff: function(){ miss('syncOff'); },
  syncPick: function(){ miss('syncPick'); },
  syncRead: function(){ miss('syncRead'); },
  syncWrite: function(){ miss('syncWrite'); },
  testReminder: function(){ miss('testReminder'); },
  /* 11.17 — tarjima serverda (NLLB-200, CTranslate2). Ilovadagi interfeys bilan bir xil:
     N.translate(id, matn, src, dst) → App.onTr(id, 'ok'|'fail'|'skip', natija) */
  translate: function (id, text, src, dst) {
    var sid = String(id);
    if (!MT.said) { MT.said = 1; fire('onMt', 'loading'); }
    fetch('/api/web/tr', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: String(text || ''), src: src || 'uz', dst: dst || 'en' })
    })
      .then(function (r) {
        if (r.status === 503) { MT.ok = false; throw new Error('model'); }
        if (r.status === 429) throw new Error('chegara');
        if (!r.ok) throw new Error(String(r.status));
        return r.json();
      })
      .then(function (j) {
        MT.ok = true; fire('onMt', 'ready');
        var o = (j && j.out) || {};
        fire('onTr', sid, 'ok', o[dst] || o[Object.keys(o)[0]] || '');
      })
      .catch(function (e) {
        fire('onMt', 'ready');
        fire('onTr', sid, 'fail', String(e && e.message || e));
      });
  },
  /* bir matnni darhol uchala tilga: {uz, ru, en} */
  translateAll: function (id, text, src) {
    var sid = String(id);
    fetch('/api/web/tr', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: String(text || ''), src: src || 'uz', all: true })
    })
      .then(function (r) { return r.ok ? r.json() : r.text().then(function (t) { throw new Error(t || r.status); }); })
      .then(function (j) { fire('onTrAll', sid, 'ok', JSON.stringify((j && j.out) || {})); })
      .catch(function (e) { fire('onTrAll', sid, 'fail', String(e && e.message || e)); });
  },
  ttsCacheClear: function(){ miss('ttsCacheClear'); },
  ttsCacheInfo: function(){ miss('ttsCacheInfo'); return '{}'; },
  ttsHas: function(){ miss('ttsHas'); return false; },
  ttsPrefetch: function(){ miss('ttsPrefetch'); },
  ttsPrefetchBg: function(){ miss('ttsPrefetchBg'); },
  ttsVoice: function(){ miss('ttsVoice'); return ''; },
  uzBaseDownload: function(){ miss('uzBaseDownload'); },
  uzBaseReady: function(){ miss('uzBaseReady'); return false; },
  uzDownload: function(){ miss('uzDownload'); },
  uzEngine: function(){ miss('uzEngine'); return ''; },
  uzImport: function(){ miss('uzImport'); },
  /* 11.19.2: TTS talaffuz lugʻati («yozilishi = oʻqilishi») — brauzerda localStorage'da.
     Avval stub '{}' qaytarardi va ext35 uni «nat bazasi» deb olib, foydalanuvchi qatorlarini oʻchirardi. */
  uzLexGet: function () { try { return localStorage.getItem('uzLex') || ''; } catch (e) { return ''; } },
  uzLexSet: function (v) { try { localStorage.setItem('uzLex', String(v == null ? '' : v)); } catch (e) {} },
  uzMmsReady: function(){ miss('uzMmsReady'); return false; },
  uzTtsBundled: function(){ miss('uzTtsBundled'); return false; },
  uzTtsDelete: function(){ miss('uzTtsDelete'); },
  uzTtsDownload: function(){ miss('uzTtsDownload'); },
  uzUpdCheck: function(){ miss('uzUpdCheck'); },
    /* tashxis uchun: tayyor audio blobini xuddi diktovka kabi yuboradi */
    __vad: function () { return JSON.stringify({ floor: VADfloor, th: vadTh(), lvl: REClvl, voice: VADvoice }); },
    __send: function (blob, lang) {
      REClang = String(lang || 'uz').slice(0, 2);
      SEGgot = false; SEGfin = true; segPush(blob, true);
    },
    __missing: function () { return JSON.parse(JSON.stringify(MISS)); }
  };
  window.OVZ_NAT_WEB = W;

  /* Ilova tayyor boʻlgach, serverdagi kutubxonani bir marta olib kelamiz —
     shunda kitoblar istalgan qurilmada roʻyxatda koʻrinadi. */
  (function libBoot() {
    var n = 0;
    var iv = setInterval(function () {
      n++;
      var a = window.App;
      if (a && typeof a.onLibAdd === 'function') {
        clearInterval(iv);
        LIBW.meYangila();          /* kim ekanimiz keshga — fayl oynasi tez ochilsin */
        LIBW.sync(false);
        SYNC.boot();
      } else if (n > 60) {
        clearInterval(iv);
      }
    }, 500);
  })();
})();
