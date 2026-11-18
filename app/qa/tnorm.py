"""A2 · UzNorm (Java) regressiya testi: sana, vaqt, vaqt oraligʻi, foiz, birlik, telefon, qisqartma oʻqilishi."""
import os, subprocess, tempfile, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,'..','src','uz','ovozxat','UzNorm.java')
CASES=[("25.10.2026","икки минг йигирма олтинчи йил йигирма бешинчи октябр"),
 ("14:30","ўн тўрт ўттиз"),("10:00–18:00","ўндан ўн саккизгача"),("9:30-13:00 gacha","тўққиз ўттиздан ўн учгача"),
 ("15%","ўн беш фоиз"),("2,5 kg","икки бутун ўндан беш килограмм"),("500 ml","беш юз миллилитр"),
 ("+998 90 123 45 67","плюс тўққиз юз тўқсон саккиз, тўқсон, бир юз йигирма уч, қирқ беш, олтмиш етти"),
 ("BMT","Бирлашган Миллатлар Ташкилоти"),("III bob","учинчи боб"),("$100","бир юз доллар"),("-5°C","минус беш даража сельсий"),
 # 11.9: qisqartmalar va farmakopeyalar
 ("va h.k.","ва ҳоказо"),("kitob, daftar va b.","ва бошқалар"),("Ph. Eur. talablari","европа фармакопеяси талаблари"),("USP-NF","ю эс пи эн эф"),
 ("Ph. Int.","халқаро фармакопея"),("COVID-19","ковид ўн тўққиз"),("2026 y.","икки минг йигирма олти йил")]
d=tempfile.mkdtemp(); fails=0
try:
  p=os.path.join(d,'uz','ovozxat'); os.makedirs(p); shutil.copy(SRC,p)
  arr=','.join('"'+a.replace('\\','\\\\').replace('"','\\"')+'"' for a,_ in CASES)
  open(os.path.join(p,'TN.java'),'w',encoding='utf-8').write('package uz.ovozxat; public class TN { public static void main(String[] a) throws Exception { java.io.PrintStream o=new java.io.PrintStream(System.out,true,"UTF-8"); for(String s:new String[]{'+arr+'}) o.println(UzNorm.normalize(s)); } }')
  subprocess.run(['javac','-encoding','UTF-8','-nowarn','-d',os.path.join(d,'out')]+[os.path.join(p,f) for f in os.listdir(p)],check=True,capture_output=True)
  out=subprocess.run(['java','-cp',os.path.join(d,'out'),'uz.ovozxat.TN'],capture_output=True,check=True).stdout.decode('utf-8').splitlines()
  for (src,want),got in zip(CASES,out):
    good=want in got; fails+=0 if good else 1
    print(('  ✓ ' if good else '  ✗ ')+f'{src} → {got}')
finally: shutil.rmtree(d,ignore_errors=True)
print('FAILS:',fails)
