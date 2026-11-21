// Mock of the Android "Native" bridge for headless UI tests (served over http://127.0.0.1:PORT/)
(function(){
  /* 11.10: eski sinovlar uchun Sozlamalar va bosh ekran rejasining yigʻilmagan koʻrinishi (ext97 FLAT); yangi koʻrinish — t101 */
  try{localStorage.setItem('set97flat','1')}catch(e){}
  /* 11.12: kirish majburiy — eski sinovlar ixtiyoriy oqimni tekshiradi (authRequired:false bilan bir xil); majburiy oqim — t103 */
  try{localStorage.setItem('authOpt','1')}catch(e){}
  /* 11.13: eski sinovlar — koʻp qadamli tanishuv (ext50) va parolli kirish oynasi (ext66); yangi bitta ekran (ext114) va parolsiz kirish (ext115) — t114/t115 */
  try{localStorage.setItem('uxLegacy','1')}catch(e){}
  const store={};
  const sync=(url)=>{const x=new XMLHttpRequest();x.open('GET',url,false);try{x.send();return x.status===200?x.responseText:''}catch(e){return ''}};
  const calls=[]; window.__calls=calls;
  const log=(n,a)=>{calls.push([n,...a]);};
  window.__audios=[{id:'a1',title:'Test diktovka',src:'dict',created:Date.now()-86400000,dur:2600,text:'Salom dunyo. Bu test audio',lang:'uz',size:40000},{id:'a2',title:'Hujjat audio',src:'doc',created:Date.now()-3600000,dur:9000,text:'Lorem ipsum',lang:'en',size:120000}];
  window.Native={
    ocrAvail:()=>true, ocrLangs:()=>JSON.stringify({installed:['eng','uzb'],all:['uzb','uzb_cyrl','rus','eng']}), ocrDownload(l){log('ocrDownload',arguments);setTimeout(()=>window.App&&App.onOcr&&App.onOcr('dl',l,'100'),20)},
    ocrRun(id,b,l){log('ocrRun',arguments);setTimeout(()=>window.App&&App.onOcr&&App.onOcr('done',id,JSON.stringify({text:'Mock OCR matni. Ikkinchi gap.',words:[{t:'Mock',x:10,y:10,w:60,h:20,c:95},{t:'OCR',x:80,y:10,w:50,h:20,c:95}],w:1000,h:1400})),30)},
    webOpen(u,t){log('webOpen',arguments)}, webClose(){}, googleClient(){}, googleSignIn(id){log('googleSignIn',arguments);setTimeout(()=>window.App&&App.onApi&&App.onApi(id,JSON.stringify({ok:true,idToken:'mock',email:'test@example.com',name:'Test'})),20)},
    libConvert(u){log('libConvert',arguments);setTimeout(()=>window.App&&App.onLib&&App.onLib('convert',JSON.stringify({ok:true,id:'cv1',name:'konvert.pdf',uri:'content://cv1',size:1000,ext:'pdf'})),30)},
    uzEngine:()=>'v2', ttsVoices:()=>JSON.stringify([{lang:'ru-RU',name:'ru',net:false},{lang:'en-US',name:'en',net:false}]), ttsInstall(){log('ttsInstall',arguments)}, appMode(){}, appModeGet:()=>'pro',
    hasModel:(l)=>true, isDark:()=>false, isOnline:()=>true,
    load:(k)=>store[k]||'', save:(k,v)=>{store[k]=v;return true}, asset:(n)=>sync('/'+n),
    exportFile(){log('exportFile',arguments)}, exportZip(){log('exportZip',arguments)}, importFile(){log('importFile',arguments)}, paste:()=>'',
    download(l){log('download',arguments)}, cancelTr(){}, hasMt:()=>true, translate(id,t,s,d){log('translate',arguments);setTimeout(()=>window.App&&App.onTr&&App.onTr(id,'ok','['+d+'] '+t),50)},
    speak(t,l){log('speak',arguments);setTimeout(()=>window.App&&App.onTts&&App.onTts('done',''),30)}, stopSpeak(){}, ttsHas:()=>true, uzTtsReady:()=>true,
    diag:()=>JSON.stringify({android:'16',sdk:36,device:'mock',ttsReady:true,ttsEngine:'mock',voice_uz:true,voice_ru:true,voice_en:true,uzTts:true,asr_uz:true,asr_ru:true,asr_en:true,mt:true,mic:true,notif:true,recognizer:true,pipeCapable:true,free:1e10,audioN:0,app:'test'}),
    storageInfo:()=>JSON.stringify({asr_uz:5e7,asr_ru:5e7,asr_en:5e7,mt:9e8,uztts:1.1e8,audio:0,audioN:0,free:1e10}),
    deleteModel:()=>true, uzTtsDelete(){}, uzTtsDownload(){}, setRate(){}, speakNow(){log('speakNow',arguments)},
    setReminder(){log('setReminder',arguments)}, setReminderText(){}, testReminder(){log('testReminder',arguments)}, setWidget(){}, backupChanged(){},
    startScreen:()=>'', start(l){log('start',arguments);window.__rec=true;setTimeout(()=>App.onState('listening','vosk'),80);
      let i=0;const ph=['salom','salom bugun','salom bugun ob-havo'];window.__recT=setInterval(()=>{if(!window.__rec)return;if(i<3)App.onPartial(JSON.stringify({partial:ph[i++]}));else{App.onResult(JSON.stringify({text:'salom bugun ob-havo juda yaxshi'}));i=0}},700)},
    stop(){log('stop',arguments);window.__rec=false;clearInterval(window.__recT);setTimeout(()=>{App.onResult(JSON.stringify({text:'oxirgi gap'}));App.onState('idle','')},100)}, copy(){log('copy',arguments)}, setDictRec(){}, setNotifChannel(){},
    pickDoc(){log('pickDoc',arguments)}, auSynth(){log('auSynth',arguments)}, auSynthCancel(){},
    auList:()=>JSON.stringify(window.__audios.filter(a=>!a.del)), auMeta:(id)=>JSON.stringify(Object.assign({segments:[{t0:0,t1:1200,text:'Salom dunyo'},{t0:1200,t1:2600,text:'Bu test audio'}]},window.__audios.find(a=>a.id===id)||{})),
    auUndelete:(id)=>{const a=window.__audios.find(a=>a.id===id);if(a)a.del=false;return !!a}, auOpen:()=>true, auPlay(){log('auPlay',arguments)}, auPause(){}, auSeek(){}, auSpeed(){}, auLoop(){}, auStop(){},
    auState:()=>JSON.stringify({playing:false,pos:0,dur:0}), auDelete:(id)=>{const a=window.__audios.find(a=>a.id===id);if(a)a.del=true;log('auDelete',arguments);return !!a}, auRename:()=>true, auShare(){log('auShare',arguments)},
    vibrate(){log('vibrate',arguments)}, crashLog:()=>'2026-10-07 21:00:00 [main] mock Android 16\njava.lang.RuntimeException: test\n', clearCrashLog(){log('clearCrash',arguments)}, openUrl(){log("openUrl",arguments)}, openTtsSettings(){log("openTtsSettings",arguments)}, ttsMode:()=>window.__ttsMode||"online", setTtsMode(m){window.__ttsMode=m;log("setTtsMode",arguments)}, ttsVoice:()=>window.__ttsVoice||"f", setTtsVoice(v){window.__ttsVoice=v;log("setTtsVoice",arguments)}, ttsUzEngine:()=>window.__ttsUz||"lex", setTtsUzEngine(v){window.__ttsUz=v;log("setTtsUzEngine",arguments)}, ttsCacheInfo:()=>JSON.stringify({bytes:3145728,n:12}), ttsCacheClear(){log("ttsCacheClear",arguments)}, ttsPrefetch(){log("ttsPrefetch",arguments);setTimeout(()=>App.onTtsPrefetch&&App.onTtsPrefetch("done","3/3"),50)}, uzTtsBundled:()=>true, uzOfflineModel:()=>window.__uzOff||"lex", setUzOfflineModel(v){window.__uzOff=v;log("setUzOfflineModel",arguments)}, uzMmsReady:()=>false, ttsOnlineNow:()=>(window.__ttsMode||"online")==="online", appVersion:()=>'test', share(){log('share',arguments)},
    appChannel:()=>window.__ch||'side', appCode:()=>window.__code||1000, notifAllowed:()=>window.__notifOk!==false, noticesConfig(){log('noticesConfig',arguments)}, noticesSeen(){log('noticesSeen',arguments)}
  };
})();
