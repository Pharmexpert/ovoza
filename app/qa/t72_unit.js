// 10.2.3 ext72 birlik testi: PDF sahifa tahlili, jadval, havolalar, kichik bosh harf, raqamli bloklar
const fs=require('fs');let fails=0;const ok=(c,m)=>{console.log((c?'  ✓ ':'  ✗ ')+m);if(!c)fails++};
global.window=global;global.LS={_:{},get(k,d){return k in this._?this._[k]:d},set(k,v){this._[k]=v}};global.I18={map:new Map()};global.t18=s=>s;
global.document={addEventListener(){},getElementById(){return null}};global.App={};
eval(fs.readFileSync(__dirname+'/../ext/ext72.js','utf8'));
const X=window.__o72;window.__o34={R:{lang:'en'}};
// sintetik sahifa: 612x792, asosiy shrift 10
const it=(s,x,y,h=10,eol=true)=>({str:s,transform:[h,0,0,h,x,y],width:s.length*h*0.5,height:h,hasEOL:eol});
const vp={height:792,width:612,convertToViewportPoint:(x,y)=>[x,792-y]};
const items=[
 it('Chapter 1 Entrepreneurs 5',72,770,8),
 it('THE REWARD OF INDEPENDENCE',72,700,11),
 it('The desire for independence is often cited as the most powerful',72,680,10,false),it('3',400,684,6),it('',405,680,10,true),
 it('motivator for many owners. In fact, 57 percent of Canadians want it.',72,668),
 it('TABLE 1-1 Total Number of Employer Businesses',72,620,9),
 it('Provinces/ Territories Total Small (1-99) Medium',72,600,9),
 it('NewfouNdlaNd 17,335 17,090 233 12 40.5 1,940',72,588,9),
 it('aNd labrador',72,578,9),
 it('PriNce edward islaNd 5,615 5,547 64 4 46.6 953',72,566,9),
 it('Nova Scotia 29,686 29,179 468 39 38.0 1,247',72,554,9),
 it('Quebec 236,688 232,531 3,830 327 35.6 1,461',72,542,9),
 it('Sources: Statistics Canada, Business Register, http://www.ic.gc.ca/eic/site/061.nsf',72,520,7),
 it('Our definition, however, does exclude salaried managers of larger corporations.',72,480),
 it('Copyright 2016 Nelson Education Ltd. All Rights Reserved.',72,30,6),
 it('may be suppressed from the eBook and/or eChapter(s).',72,22,6),
];
const out=X.page({items},vp,38,'b1');
console.log(out.split('\n\n').map(p=>'   | '+p.replace(/\n/g,' / ')).join('\n'));
ok(!/Chapter 1 Entrepreneurs/.test(out),'kolontitul olib tashlandi');
ok(!/Copyright|suppressed/.test(out),'mualliflik huquqi qatorlari olib tashlandi');
ok(!/Sources:/.test(out),'kichik shriftdagi manba (izoh) oʻtkazildi');
ok(!/powerful 3|powerful3/.test(out),'izoh raqami (yuqori indeks) olib tashlandi');
ok(/Newfoundland/.test(out)&&/and labrador/.test(out)&&/Prince edward island/.test(out),'kichik bosh harf nuqsoni tuzatildi');
ok(X.TBL.size===1,'jadval roʻyxatga olindi ('+X.TBL.size+')');
const e=[...X.TBL.values()][0];ok(e&&e.nr===4,'jadval qatorlari soni 4 ('+(e&&e.nr)+')');
ok(e&&/TABLE 1-1/.test(e.cap),'jadval sarlavhasi bogʻlandi');
// gaplarga boʻlish (ext34 splitSent ning soddalashtirilgani) va ovoz roʻyxati
const sents=out.split(/\n\n/).flatMap(p=>p.replace(/\s+/g,' ').split(/(?<=[.!?])\s+(?=[A-Z])/)).map(s=>s.trim()).filter(Boolean);
const sp=X.speak(sents,'en');
sents.forEach((s,i)=>console.log('   '+JSON.stringify(s.slice(0,50))+' → '+JSON.stringify(sp[i].slice(0,70))));
ok(sp.length===sents.length,'roʻyxat uzunligi saqlandi');
const ti=sents.findIndex(s=>/17,335/.test(s));ok(ti>=0&&/^Table with 4 rows/.test(sp[sents.findIndex(s=>e.flat.includes(s))]),'jadval oʻrniga qisqa xulosa');
ok(!sp.some(x=>/17,335|236,688/.test(x)),'jadval raqamlari oʻqilmaydi');
ok(sp.some(x=>x==='The reward of independence.'),'katta harfli sarlavha → oddiy gap + nuqta');
// havolalar va belgilar
const c=X.cleanSay('25–28; http:// tripleflip.ca/; and Rebecca Horan, available at: http://metronews.ca/voices/x/280336/ ////','en');
console.log('   '+c);ok(!/http|tripleflip|metronews|\//.test(c),'havola va slashlar tozalandi');
ok(X.cleanSay('eBook and/or eChapter(s)','en')==='Ebook and or echapter(s).'||/and or/.test(X.cleanSay('eBook and/or eChapter(s)','en')),'and/or → and or');
ok(X.numHeavy('17,335 17,090 233 12 40.5 1,940 5,615')&&!X.numHeavy('In 2011, 2.67 million Canadians were self-employed.'),'raqamli blok aniqlanadi, oddiy gap emas');
const sp2=X.speak(['Results:','12 34 56 78 90 11','22 33 44 55 66 77','Done here.'],'uz');
ok(sp2[1]==='Raqamli maʼlumotlar oʻtkazib yuborildi.'&&sp2[2]==='','raqamli ketma-ketlik bir marta eʼlon qilinadi ('+JSON.stringify(sp2)+')');
// izohlar «sahifa oxirida» rejimi
X.set('notes','end');const out2=X.page({items},vp,38,'b1');ok(/Notes: .*Sources: Statistics Canada/.test(out2),'izohlar sahifa oxirida');X.set('notes','skip');
// AI jadval xulosasi (foydalanuvchining Claude kaliti — mock)
let asked=null;window.__ai={has:()=>true,ask:async(sys,u)=>{asked=[sys,u];return '**Ontario** and Quebec hold most businesses.'}};X.set('ai',1);X.TBL.clear();
X.page({items},vp,39,'b1');
setTimeout(()=>{const e2=[...X.TBL.values()][0];ok(asked&&/English/.test(asked[0])&&/17,335/.test(asked[1]),'AI ga jadval qatorlari yuborildi');
  ok(X.tableSay(e2,'en')==='Ontario and Quebec hold most businesses.','AI xulosasi ovozga beriladi (markdown tozalangan)');
  console.log('FAILS:',fails);process.exit(fails?1:0)},50);
