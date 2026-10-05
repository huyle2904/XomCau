"""Canh quota Claude 7 ngay: cham NGUONG thi dung moi terminal con (Esc) va ghi co dung."""
import re, subprocess, sys, time, json, os

NGUONG = float(sys.argv[1]) if len(sys.argv) > 1 else 69.0
CO = os.path.join(os.environ.get('TEMP', '.'), 'xomcau-spec', 'DUNG-QUOTA.txt')
MAIN = 'term_7113ea56'
ORCA = r'C:\Users\Administrator\AppData\Local\Programs\orca\resources\bin\orca.exe'


def dung_7ngay():
    out = subprocess.run('omp usage', shell=True, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    m = re.search(r'Claude 7 Day\s+\S+\s+([\d.]+)% used', out)
    return float(m.group(1)) if m else None


def terminal_con():
    out = subprocess.run('orca terminal list --json', shell=True, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    try:
        d = json.loads(out)
    except Exception:
        return []
    ds = d.get('result', {}).get('terminals', [])
    return [t['handle'] for t in ds if not t['handle'].startswith(MAIN)]


while True:
    p = dung_7ngay()
    print(time.strftime('%H:%M:%S'), 'Claude 7 Day', p, flush=True)
    if p is not None and p >= NGUONG:
        for h in terminal_con():
            for _ in range(3):
                subprocess.run([ORCA, 'terminal', 'send', '--terminal', h, '--text', '\x1b', '--interrupt', '--json'], capture_output=True)
                time.sleep(0.7)
        with open(CO, 'w', encoding='utf-8') as f:
            f.write(f'{time.ctime()} Claude 7 Day {p}% >= {NGUONG}%: da dung moi terminal con\n')
        print('DA DUNG', flush=True)
        break
    time.sleep(60)
