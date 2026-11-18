const fs=require('fs');const src=fs.readFileSync(require('path').join(__dirname,'..','ext','ext68.js'),'utf8');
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
/* 11.8: soat, telefon, oraliq, yarim, qoʻshimchali son, kirish soʻzi, yangi qator, oʻchirish buyrugʻi */
cases.push(["soat o'n to'rt o'ttizda uchrashamiz","Soat 14:30 da uchrashamiz."],
 ["telefon raqamim to'qson bir ikki yuz o'ttiz to'rt ellik olti yetmish sakkiz","Telefon raqamim 91 234 56 78."],
 ["uch to'rt kun dam oldim","3–4 kun dam oldim."],["ikki yarim kilogramm olma","2,5 kg olma."],
 ["birinchidan bu muhim ikkinchidan bu oson","Birinchidan, bu muhim, ikkinchidan, bu oson."],
 ["men toshkentda yashayman yangi qator ertaga samarqandga boraman","Men Toshkentda yashayman.\nErtaga Samarqandga boraman."],
 ["matnda xato bor oxirgi so'zni o'chir","Matnda xato."],["oltmish besh foizi bajarildi","65 foizi bajarildi."],
 ["o'zbekiston respublikasi vazirlar mahkamasining qarori","O'zbekiston Respublikasi Vazirlar Mahkamasining qarori."]);
let ok=0;for(const [a,b] of cases){const r=UZP.post(a);const g=r===b;ok+=g;console.log((g?'✓ ':'✗ ')+r+(g?'':'   ← kutilgan: '+b))}
console.log(ok+'/'+cases.length);if(ok!==cases.length)process.exitCode=1;
