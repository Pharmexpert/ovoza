# tinyasrd — veb platforma uchun diktovka ishchisi

`tinyasrd.rs` — tinyasr kutubxonasi ustidagi ingichka qobiq: model bir marta yuklanadi,
soʻng stdin orqali kelgan topshiriqlar bajariladi. Serverda `asrweb.py` uni hovuz sifatida boshqaradi.

## Yigʻish (statik, har qanday x86_64 Linux uchun)

```bash
git clone https://github.com/dkaraush/tinyasr      # GPL-3.0
rustup target add x86_64-unknown-linux-musl
# Cargo.toml.example ni Cargo.toml qilib, tinyasr yoʻlini koʻrsating
RUSTFLAGS="-C target-feature=+crt-static" cargo build --release --target x86_64-unknown-linux-musl
```

Natija: `target/x86_64-unknown-linux-musl/release/tinyasrd` (~1,4 MB, statik).

## Protokol

```
ishga tushirish: tinyasrd <asr.tzf[.gz]> <vad.onnx[.gz]> [threads]
stdout (bir marta): {"ready":true,"threads":2}
stdin  (har qator): <lang>\t<16 kHz mono f32le xom audio fayl yoʻli>
stdout (har qator): {"ok":true,"text":"...","sec":0.42}
```

## Serverdagi joyi

| Nima | Qayerda |
| --- | --- |
| Ijro fayli | `/var/lib/ovoza/bin/tinyasrd` |
| Modellar | `/var/lib/ovoza/models/tiny_uz.tzf.gz`, `tiny_enruuk.tzf.gz`, `silero_vad.onnx.gz` |
| Sozlama | `/etc/systemd/system/ovoza.service.d/asrweb.conf` |
| Python tomoni | `ovoza_admin/asrweb.py`, marshrut `api2.py` dagi `/api/web/asr` |

## Oʻlchangan tezlik

Konteynerda, 2 oqim: 13,7 s oʻzbekcha audio — 1,4 s; 16,9 s ruscha — 1,4 s; 10,6 s inglizcha — 0,4 s.
