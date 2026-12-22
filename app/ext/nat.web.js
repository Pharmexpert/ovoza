/* nat.web.js — 11.15.0 · Ovoza veb adapteri.
   APK'da sahifa telefonga `window.Native` orqali murojaat qiladi. Brauzerda u yo'q, shuning uchun
   shu yerda o'sha 174 metodning veb muqobili turadi. index.base.html da:
       const N = window.Native || window.OVZ_NAT_WEB || {…}
   ya'ni Android'da hech narsa o'zgarmaydi, brauzerda esa shu obyekt ishlaydi.
   Hali ko'chirilmagan metod miss() ni chaqiradi: u xato bermaydi, faqat ro'yxatga yozadi —
   OVZ_NAT_WEB.__missing() hozirgacha nimalar so'ralganini qaytaradi. */
(function () {
  'use strict';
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
  var RECon = false, RECmr = null, RECbuf = [], RECstream = null, RECctx = null, RECan = null,
      RECtick = 0, REClvl = 0, REClang = 'uz', RECbusy = false;
  function app() { return window.App || null; }
  function state(s, m) { var A = app(); if (A && A.onState) try { A.onState(s, m || ''); } catch (e) {} }
  function toast(m) { var A = app(); if (A && A.onToast) try { A.onToast(m); } catch (e) {} else if (window.console) console.warn(m); }
  function level() {
    if (!RECan) return;
    var b = new Uint8Array(RECan.frequencyBinCount); RECan.getByteTimeDomainData(b);
    var s = 0; for (var i = 0; i < b.length; i++) { var v = (b[i] - 128) / 128; s += v * v; }
    REClvl = Math.min(1, Math.sqrt(s / b.length) * 4);
  }
  function freeMic() {
    try { if (RECtick) clearInterval(RECtick); } catch (e) {}
    RECtick = 0; REClvl = 0; RECan = null;
    try { if (RECctx) RECctx.close(); } catch (e) {}
    RECctx = null;
    try { if (RECstream) RECstream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {}
    RECstream = null; RECmr = null;
  }
  function send() {
    var parts = RECbuf.slice(); RECbuf = []; freeMic();
    if (!parts.length || RECbusy) { state('idle'); return; }
    RECbusy = true;
    var blob = new Blob(parts, { type: (parts[0] && parts[0].type) || 'audio/webm' });
    fetch('/api/web/asr?lang=' + encodeURIComponent(REClang), {
      method: 'POST', body: blob, credentials: 'same-origin',
      headers: { 'Content-Type': blob.type || 'application/octet-stream' }
    })
      .then(function (r) { return r.ok ? r.json() : r.text().then(function (t) { throw new Error(t || r.status); }); })
      .then(function (j) {
        var A = app(), t = (j && j.text) || '';
        if (t && A && A.onResult) A.onResult(JSON.stringify({ text: t }));
        else if (!t) toast('Hech narsa eshitilmadi');
      })
      .catch(function (e) {
        var m = String(e && e.message || e);
        toast(m.indexOf('429') >= 0 ? 'Kunlik chegara tugadi' : 'Tanish xizmati javob bermadi');
      })
      .then(function () { RECbusy = false; state('idle'); });
  }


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
    asset: function () { return '[]'; },
    exportFile: function (name, text, mime) { return dl(name, new Blob([String(text == null ? '' : text)], { type: mime || 'text/plain;charset=utf-8' })); },
    saveB64: function (name, b64, mime) { return dl(name, b2blob(b64, mime)); },
    download: function (url) { W.openUrl(url); },
    notifAllowed: function () { try { return Notification.permission === 'granted'; } catch (e) { return false; } },
    setUiLang: function () {},
    setStatusColor: function () {},
    sysSettings: function () { miss('sysSettings'); },
    openTtsSettings: function () { miss('openTtsSettings'); },
    /* TTS: rus va ingliz — brauzer ovozi; o'zbekcha server sintezini kutadi (2-bosqich) */
    speak: function (text, lang) {
      var L = String(lang || 'uz');
      if (L.indexOf('uz') === 0) { miss('speak:uz'); return; }
      try {
        var u = new SpeechSynthesisUtterance(String(text == null ? '' : text));
        u.lang = L.indexOf('ru') === 0 ? 'ru-RU' : 'en-US';
        speechSynthesis.cancel(); speechSynthesis.speak(u);
      } catch (e) { miss('speak'); }
    },
    speakNow: function (t, l) { W.speak(t, l); },
    stopSpeak: function () { try { speechSynthesis.cancel(); } catch (e) {} },

    /* ——— diktovka: mikrofon → server (2-bosqich) ——————————————————————————— */
    hasModel: function () { return true; },          /* server tanlaydi, qurilmaga model kerak emas */
    asrInfo: function () { return JSON.stringify({ engine: 'tinyasr-server', web: true }); },
    noiseSup: function () { return true; },
    setNoiseSup: function () {},
    dictBg: function () { return false; },
    setDictBg: function () {},
    setDictRec: function () {},
    micLevel: function () { return REClvl; },
    start: function (lang, offline) {
      if (RECon) return;
      RECon = true; REClang = String(lang || 'uz').slice(0, 2);
      state('listening');
      navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, noiseSuppression: true, echoCancellation: true } })
        .then(function (st) {
          RECstream = st;
          try {
            var AC = window.AudioContext || window.webkitAudioContext;
            RECctx = new AC(); var src = RECctx.createMediaStreamSource(st);
            RECan = RECctx.createAnalyser(); RECan.fftSize = 512; src.connect(RECan);
            RECtick = setInterval(level, 100);
          } catch (e) {}
          var mime = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg;codecs=opus']
            .filter(function (m) { try { return MediaRecorder.isTypeSupported(m); } catch (e) { return false; } })[0];
          RECmr = mime ? new MediaRecorder(st, { mimeType: mime, audioBitsPerSecond: 32000 }) : new MediaRecorder(st);
          RECbuf = [];
          RECmr.ondataavailable = function (e) { if (e.data && e.data.size) RECbuf.push(e.data); };
          RECmr.onstop = send;
          RECmr.start(1000);
        })
        .catch(function (e) {
          RECon = false; state('idle');
          toast(e && e.name === 'NotAllowedError' ? 'Mikrofonga ruxsat berilmadi' : 'Mikrofon ochilmadi');
        });
    },
    stop: function () {
      if (!RECon) return;
      RECon = false; state('thinking');
      try { if (RECmr && RECmr.state !== 'inactive') RECmr.stop(); else send(); } catch (e) { send(); }
    },


    /* ——— hali ko'chirilmagan ——— */
  aiAsk: function(){ miss('aiAsk'); },
  aiKeyInfo: function(){ miss('aiKeyInfo'); return '{}'; },
  aiKeySet: function(){ miss('aiKeySet'); },
  aiModel: function(){ miss('aiModel'); return ''; },
  aiModelSet: function(){ miss('aiModelSet'); },
  api: function(){ miss('api'); },
  apiDevice: function(){ miss('apiDevice'); return ''; },
  asrDeviceDownload: function(){ miss('asrDeviceDownload'); return false; },
  asrSet: function(){ miss('asrSet'); },
  assetB64: function(){ miss('assetB64'); return ''; },
  auDelete: function(){ miss('auDelete'); return false; },
  auEditSeg: function(){ miss('auEditSeg'); return false; },
  auList: function(){ miss('auList'); return '[]'; },
  auLoop: function(){ miss('auLoop'); },
  auMeta: function(){ miss('auMeta'); return '{}'; },
  auOpen: function(){ miss('auOpen'); return false; },
  auPause: function(){ miss('auPause'); },
  auPlay: function(){ miss('auPlay'); },
  auRename: function(){ miss('auRename'); return false; },
  auSeek: function(){ miss('auSeek'); },
  auShare: function(){ miss('auShare'); },
  auSpeed: function(){ miss('auSpeed'); },
  auState: function(){ miss('auState'); return '{}'; },
  auStop: function(){ miss('auStop'); },
  auSynth: function(){ miss('auSynth'); },
  auSynthCancel: function(){ miss('auSynthCancel'); },
  auSynthStopKeep: function(){ miss('auSynthStopKeep'); },
  auTitle: function(){ miss('auTitle'); },
  backupChanged: function(){ miss('backupChanged'); },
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
  googleClient: function(){ miss('googleClient'); },
  googleSignIn: function(){ miss('googleSignIn'); },
  hasMt: function(){ miss('hasMt'); return false; },
  importFile: function(){ miss('importFile'); },
  libConvert: function(){ miss('libConvert'); },
  libDownload: function(){ miss('libDownload'); },
  libHttp: function(){ miss('libHttp'); },
  libParse: function(){ miss('libParse'); },
  libParsed: function(){ miss('libParsed'); return '{}'; },
  libPick: function(){ miss('libPick'); },
  libPickFolder: function(){ miss('libPickFolder'); },
  libRange: function(){ miss('libRange'); return ''; },
  libRescan: function(){ miss('libRescan'); },
  libSize: function(){ miss('libSize'); return 0; },
  noteRemind: function(){ miss('noteRemind'); },
  noteReminders: function(){ miss('noteReminders'); return '[]'; },
  noticesSeen: function(){ miss('noticesSeen'); },
  ocrAvail: function(){ miss('ocrAvail'); return false; },
  ocrDownload: function(){ miss('ocrDownload'); },
  ocrLangs: function(){ miss('ocrLangs'); return '[]'; },
  ocrRun: function(){ miss('ocrRun'); },
  padFetch: function(){ miss('padFetch'); },
  padState: function(){ miss('padState'); return '{}'; },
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
  readStart: function(){ miss('readStart'); },
  readStop: function(){ miss('readStop'); },
  secAuth: function(){ miss('secAuth'); },
  secAvail: function(){ miss('secAvail'); return 0; },
  secHas: function(){ miss('secHas'); return false; },
  secStore: function(){ miss('secStore'); },
  setNotifChannel: function(){ miss('setNotifChannel'); },
  setPauseScale: function(){ miss('setPauseScale'); },
  setRate: function(){ miss('setRate'); },
  setReminder: function(){ miss('setReminder'); },
  setReminderText: function(){ miss('setReminderText'); },
  setTtsMode: function(){ miss('setTtsMode'); },
  setTtsUzEngine: function(){ miss('setTtsUzEngine'); },
  setTtsVoice: function(){ miss('setTtsVoice'); },
  setUzOfflineModel: function(){ miss('setUzOfflineModel'); },
  setUzQuality: function(){ miss('setUzQuality'); },
  setWidget: function(){ miss('setWidget'); },
  shareB64: function(){ miss('shareB64'); },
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
  translate: function(){ miss('translate'); },
  ttsCacheClear: function(){ miss('ttsCacheClear'); },
  ttsCacheInfo: function(){ miss('ttsCacheInfo'); return '{}'; },
  ttsHas: function(){ miss('ttsHas'); return false; },
  ttsMode: function(){ miss('ttsMode'); return ''; },
  ttsOnlineNow: function(){ miss('ttsOnlineNow'); return false; },
  ttsPrefetch: function(){ miss('ttsPrefetch'); },
  ttsPrefetchBg: function(){ miss('ttsPrefetchBg'); },
  ttsUzEngine: function(){ miss('ttsUzEngine'); return ''; },
  ttsVoice: function(){ miss('ttsVoice'); return ''; },
  uzBaseDownload: function(){ miss('uzBaseDownload'); },
  uzBaseReady: function(){ miss('uzBaseReady'); return false; },
  uzDownload: function(){ miss('uzDownload'); },
  uzEngine: function(){ miss('uzEngine'); return ''; },
  uzImport: function(){ miss('uzImport'); },
  uzLexGet: function(){ miss('uzLexGet'); return '{}'; },
  uzLexSet: function(){ miss('uzLexSet'); },
  uzMmsReady: function(){ miss('uzMmsReady'); return false; },
  uzOfflineModel: function(){ miss('uzOfflineModel'); return ''; },
  uzQuality: function(){ miss('uzQuality'); return ''; },
  uzTtsBundled: function(){ miss('uzTtsBundled'); return false; },
  uzTtsDelete: function(){ miss('uzTtsDelete'); },
  uzTtsDownload: function(){ miss('uzTtsDownload'); },
  uzTtsReady: function(){ miss('uzTtsReady'); return false; },
  uzUpdCheck: function(){ miss('uzUpdCheck'); },
  uzVoiceDownload: function(){ miss('uzVoiceDownload'); },
  uzVoiceInfo: function(){ miss('uzVoiceInfo'); return '{}'; },
  uzVoiceReady: function(){ miss('uzVoiceReady'); return false; },
    /* tashxis uchun: tayyor audio blobini xuddi diktovka kabi yuboradi */
    __send: function (blob, lang) { RECbuf = [blob]; REClang = String(lang || 'uz').slice(0, 2); send(); },
    __missing: function () { return JSON.parse(JSON.stringify(MISS)); }
  };
  window.OVZ_NAT_WEB = W;
})();
