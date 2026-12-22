// tinyasrd — Ovoza veb platformasi uchun doimiy ishlaydigan diktovka ishchisi.
// Model bir marta yuklanadi, so'ng stdin orqali kelgan topshiriqlar bajariladi.
//   ishga tushirish: tinyasrd <asr.tzf[.gz]> <vad.onnx[.gz]> <threads>
//   stdin  (har qator): <lang>\t<16kHz mono f32le xom audio fayl yo'li>
//   stdout (har qator): {"ok":true,"text":"...","sec":0.42}
use std::io::{BufRead, Read, Write};
use tinyasr::{Files, Models, Transcription, Word};

fn load(p: &str) -> Vec<u8> {
    if p.ends_with(".gz") {
        std::process::Command::new("gzip").args(["-dc", p]).output().expect("gzip").stdout
    } else {
        let mut b = Vec::new();
        std::fs::File::open(p).expect("fayl").read_to_end(&mut b).expect("o'qish");
        b
    }
}

fn txt(ws: &[Word]) -> String {
    let mut s = String::new();
    for w in ws {
        if !w.join && !s.is_empty() { s.push(' '); }
        s.push_str(&w.text);
    }
    s
}

fn esc(s: &str) -> String {
    let mut o = String::with_capacity(s.len() + 8);
    for c in s.chars() {
        match c {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            '\n' => o.push_str("\\n"),
            '\r' => o.push_str("\\r"),
            '\t' => o.push_str("\\t"),
            c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)),
            c => o.push(c),
        }
    }
    o
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a.len() < 3 {
        eprintln!("ishlatilishi: tinyasrd <asr.tzf[.gz]> <vad.onnx[.gz]> [threads]");
        std::process::exit(2);
    }
    let threads: usize = a.get(3).and_then(|s| s.parse().ok()).unwrap_or(2);
    let asr = load(&a[1]);
    let vad = load(&a[2]);
    let mut m = Models::load(Files { asr: &asr, vad: &vad }).expect("model yuklanmadi");
    m.set_threads(threads);
    let out = std::io::stdout();
    // tayyormiz — Python tomoni shu qatorni kutadi
    { let mut h = out.lock(); writeln!(h, "{{\"ready\":true,\"threads\":{}}}", threads).ok(); h.flush().ok(); }

    for line in std::io::stdin().lock().lines() {
        let line = match line { Ok(l) => l, Err(_) => break };
        if line.trim().is_empty() { continue; }
        let mut it = line.splitn(2, '\t');
        let lang = it.next().unwrap_or("uz-Latn").to_string();
        let path = it.next().unwrap_or("").to_string();
        let t0 = std::time::Instant::now();
        let mut h = out.lock();
        let mut buf = Vec::new();
        match std::fs::File::open(&path).and_then(|mut f| f.read_to_end(&mut buf)) {
            Ok(_) => {
                let x: Vec<f32> = buf.chunks_exact(4)
                    .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect();
                let langs = [lang.as_str()];
                let mut s = String::new();
                for ws in Transcription::new(&m, &x, &langs, 4) {
                    let t = txt(&ws);
                    if !t.is_empty() {
                        if !s.is_empty() { s.push(' '); }
                        s.push_str(&t);
                    }
                }
                writeln!(h, "{{\"ok\":true,\"text\":\"{}\",\"sec\":{:.3}}}", esc(&s), t0.elapsed().as_secs_f64()).ok();
            }
            Err(e) => { writeln!(h, "{{\"ok\":false,\"err\":\"{}\"}}", esc(&e.to_string())).ok(); }
        }
        h.flush().ok();
    }
}
