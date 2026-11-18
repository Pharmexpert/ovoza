#!/bin/bash
# Ovoza ovoz dekoderini ovoza.cloud serverida PAST USTUVORLIK bilan oʻqitish (17.10.2026).
# Colab (GPU) ishga tushsa — server-trener oʻzi toʻxtab kutadi; Colab uzilsa — 20 daqiqadan keyin oxirgi saqlangan joydan davom etadi.
# Cheklovlar: 1 protsessor yadrosi (CPUQuota=100% = 2 yadrodan 1 tasi), Nice=19, disk idle, xotira ≤ 2.9 GB (+swap), OOM boʻlsa birinchi u toʻxtatiladi.
if [ -f "$0" ] && grep -q $'\r' "$0" 2>/dev/null; then sed -i 's/\r$//' "$0"; exec bash "$0" "$@"; fi
[ -d /opt/ovoza ] && command -v systemctl >/dev/null || { echo "XATO: bu skript faqat ovoza.cloud serverida ishlaydi (yangila.bat orqali). Kompyuterda hech narsa o'zgarmadi."; exit 1; }
exec > >(tee -a /root/ovoza-train-srv.log) 2>&1
echo "== ovoza-train-srv $(date -Is)"
export DEBIAN_FRONTEND=noninteractive
TOK=/var/lib/ovoza/train.token; [ -s $TOK ] || { echo "XATO: $TOK yoʻq"; exit 1; }
id ovtrain >/dev/null 2>&1 || useradd -r -s /usr/sbin/nologin -d /var/lib/ovoza-train ovtrain
mkdir -p /var/lib/ovoza-train /opt/ovoza-train; chown ovtrain:ovtrain /var/lib/ovoza-train
install -m 640 -o root -g ovtrain $TOK /opt/ovoza-train/token
# Python muhiti (CPU torch) — bir martalik, ~1.5 GB disk
if [ ! -x /opt/ovoza-train/venv/bin/python ] || ! /opt/ovoza-train/venv/bin/python -c "import torch,transformers,speechmos" 2>/dev/null; then
  apt-get -qq install -y python3-venv >/dev/null 2>&1
  python3 -m venv /opt/ovoza-train/venv
  /opt/ovoza-train/venv/bin/pip -q install --upgrade pip
  nice -n 19 /opt/ovoza-train/venv/bin/pip -q install torch --index-url https://download.pytorch.org/whl/cpu || { echo "XATO: torch oʻrnatilmadi"; exit 1; }
  nice -n 19 /opt/ovoza-train/venv/bin/pip -q install "transformers==5.19.0" numpy scipy requests soundfile librosa onnxruntime "speechmos==0.0.1.1" || { echo "XATO: kutubxonalar oʻrnatilmadi"; exit 1; }
fi
/opt/ovoza-train/venv/bin/python -c "import torch,transformers,speechmos;print('torch',torch.__version__,'transformers',transformers.__version__)"
cat > /opt/ovoza-train/run.sh <<'R'
#!/bin/bash
# har ishga tushishda serverdagi eng yangi train_gpu.py olinadi
T=$(cat /opt/ovoza-train/token); S=http://127.0.0.1:8090/api/train; W=/var/lib/ovoza-train
curl -sf -H "X-Train-Token: $T" $S/f/train_gpu.py -o $W/train_gpu.py.new && mv $W/train_gpu.py.new $W/train_gpu.py
exec /opt/ovoza-train/venv/bin/python -u $W/train_gpu.py --work $W --server $S --token "$T" --role server --lean --threads 1 --bs 2 --max 100000 --eval 500 --target 3.75
R
chmod 755 /opt/ovoza-train/run.sh
cat > /etc/systemd/system/ovoza-train.service <<'U'
[Unit]
Description=Ovoza ovoz dekoderini past ustuvorlikda oʻqitish (Colab ishlasa kutadi)
After=network-online.target ovoza.service
[Service]
User=ovtrain
Group=ovtrain
WorkingDirectory=/var/lib/ovoza-train
Environment=MALLOC_ARENA_MAX=2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1
ExecStart=/opt/ovoza-train/run.sh
Restart=on-failure
RestartSec=300
Nice=19
CPUSchedulingPolicy=idle
IOSchedulingClass=idle
CPUQuota=100%
MemoryHigh=2300M
MemoryMax=2900M
MemorySwapMax=2000M
OOMScoreAdjust=900
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload; systemctl enable ovoza-train >/dev/null 2>&1; systemctl restart ovoza-train
sleep 60; systemctl is-active ovoza-train; journalctl -u ovoza-train -n 8 --no-pager | grep -viE "warn" | tail -6
echo "Toʻxtatish: systemctl stop ovoza-train   ·   Holat: journalctl -u ovoza-train -f"
echo "== TAYYOR"
