const fs=require('fs');const src=fs.readFileSync('/home/claude/app/ext/ext68.js','utf8');
const code=src.slice(0,src.indexOf('window.__uzPost'));
const UZP=new Function(code+';return UZP')();
const cases=[
 ["ikki ming yigirma oltinchi yil o'n to'qqizinchi dekabr kuni o'zbekiston respublikasi vazirlar mahkamasi","2026-yil 19-dekabr kuni O'zbekiston Respublikasi Vazirlar Mahkamasi."],
 ["besh milligramm taqsim millilitr","5 mg/ml."],
 ["o'ttiz yetti gradus","37°."],
 ["nol butun yigirma besh foiz","0,25 %."],
 ["besh daqiqa","5 daqiqa."],
 ["bir kuni u bozorga bordi","Bir kuni u bozorga bordi."],
 ["sinfda yigirma ikki nafar o'quvchi bor","Sinfda 22 nafar o'quvchi bor."],
 ["ertaga yomg'ir yog'adimi","Ertaga yomg'ir yog'adimi?"],
 ["men keldim lekin u ketgan edi","Men keldim, lekin u ketgan edi."],
 ["albatta bu ish bajariladi","Albatta, bu ish bajariladi."],
 ["qachon kelasiz","Qachon kelasiz?"],
 ["beshta kitob oldim","5 ta kitob oldim."],
 ["birinchi navbatda toshkentga boramiz","Birinchi navbatda Toshkentga boramiz."],
 ["salom vergul qalaysiz so'roq belgisi","Salom, qalaysiz?"],
 ["uchinchi modda","3-modda."],
 ["narxi o'n ikki ming besh yuz so'm","Narxi 12 500 so'm."],
 ["harorat o'ttiz yetti gradus selsiy","Harorat 37 °C."],
 ["yuz yigirma besh kilogramm","125 kg."],
 ["aholisi bir million ikki yuz ming kishi","Aholisi 1 200 000 kishi."],
 ["ikki ming yigirma olti yil","2026-yil."],
];
let ok=0;for(const [a,b] of cases){const r=UZP.post(a);const g=r===b;ok+=g;console.log((g?'✓ ':'✗ ')+r+(g?'':'   ← kutilgan: '+b))}
console.log(ok+'/'+cases.length);
