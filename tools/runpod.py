"""RunPod boshqaruvi (bulut sessiyasidan, brauzersiz).
  python tools/runpod.py start [--tasks gen_f,train_f,gen_m,train_m] [--gpu "NVIDIA GeForce RTX 4090"] [--count 1]
  python tools/runpod.py status          # podlar ro'yxati va narxi
  python tools/runpod.py stop <podId>    # o'chirish (terminate)
Kalitlar: ~/.runpod_key (RunPod API), ~/.ovoza_train_token (server) — tools/setup_env.sh ularni secrets.tar.gz.enc dan tiklaydi.
Pod ichida training/navoiy/rp_job.py ishlaydi (serverdan olinadi) va ish tugagach podni o'zi o'chiradi."""
import sys, os, json, argparse, requests
API = 'https://rest.runpod.io/v1'
KEY = open(os.path.expanduser('~/.runpod_key')).read().strip()
TOK = open(os.path.expanduser('~/.ovoza_train_token')).read().strip()
HD = {'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'}
GPUS = ['NVIDIA GeForce RTX 4090', 'NVIDIA RTX A6000', 'NVIDIA L40S', 'NVIDIA RTX A5000', 'NVIDIA GeForce RTX 3090']
IMAGE = 'pytorch/pytorch:2.4.1-cuda12.4-cudnn9-devel'
BOOT = ("set -x; export DEBIAN_FRONTEND=noninteractive; apt-get update -qq && apt-get install -y -qq git ffmpeg build-essential curl sox libsox-dev > /dev/null; "
        "pip install -q requests; mkdir -p /workspace/ovoza; "
        "curl -sf -H \"X-Train-Token: $OVOZA_TOKEN\" https://ovoza.cloud/ovoza/api/train/f/rp_job.py -o /workspace/rp_job.py && "
        "python -u /workspace/rp_job.py 2>&1 | tee /workspace/rp_job.log; sleep 120")

def start(a):
    gpus = [a.gpu] if a.gpu else GPUS
    body = {'name': 'ovoza-voice', 'imageName': IMAGE, 'gpuTypeIds': gpus, 'gpuCount': a.count, 'cloudType': a.cloud,
            'containerDiskInGb': 80, 'volumeInGb': 0, 'ports': [],
            'env': {'OVOZA_TOKEN': TOK, 'RUNPOD_API_KEY': KEY, 'RP_TASKS': a.tasks, 'RP_STEPS': str(a.steps), 'RP_BS': str(a.bs)},
            'dockerEntrypoint': ['bash', '-c'], 'dockerStartCmd': [BOOT]}
    r = requests.post(f'{API}/pods', headers=HD, json=body, timeout=120)
    print(r.status_code); d = r.json() if r.content else {}
    print(json.dumps({k: d.get(k) for k in ('id', 'desiredStatus', 'costPerHr', 'gpu', 'machine')} if isinstance(d, dict) else d, ensure_ascii=False, default=str)[:1500])

def status(a):
    r = requests.get(f'{API}/pods', headers=HD, timeout=60); d = r.json()
    for p in (d if isinstance(d, list) else d.get('pods', d)):
        print(p.get('id'), p.get('name'), p.get('desiredStatus'), p.get('costPerHr'), (p.get('gpu') or {}).get('displayName') if isinstance(p.get('gpu'), dict) else p.get('gpu'))

def stop(a):
    r = requests.delete(f'{API}/pods/{a.pod}', headers=HD, timeout=60); print(r.status_code, r.text[:300])

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
s = sp.add_parser('start'); s.add_argument('--tasks', default='gen_f,train_f,gen_m,train_m'); s.add_argument('--gpu', default='')
s.add_argument('--count', type=int, default=1); s.add_argument('--cloud', default='SECURE'); s.add_argument('--steps', type=int, default=100000); s.add_argument('--bs', type=int, default=32)
s.set_defaults(f=start)
sp.add_parser('status').set_defaults(f=status)
t = sp.add_parser('stop'); t.add_argument('pod'); t.set_defaults(f=stop)
a = ap.parse_args(); a.f(a)
