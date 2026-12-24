"""Direct-connect parallel Range downloader with gap-fill and size verification.
Args: url out [workers] [chunk]
"""
import sys, os, ssl, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx))
url, out = sys.argv[1], sys.argv[2]
workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
chunk = int(sys.argv[4]) if len(sys.argv) > 4 else 524288
pd = out + '.parts'; os.makedirs(pd, exist_ok=True)

req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
total = int(opener.open(req, timeout=60).headers['Content-Length'])
nparts = (total + chunk - 1) // chunk
print(f'total={total} nparts={nparts} workers={workers} chunk={chunk}', flush=True)

def need(i):
    s = i * chunk; e = min(s + chunk - 1, total - 1)
    pp = f'{pd}/p{i:05d}'
    return not (os.path.exists(pp) and os.path.getsize(pp) == e - s + 1)

def fetch(i):
    s = i * chunk; e = min(s + chunk - 1, total - 1); exp = e - s + 1
    pp = f'{pd}/p{i:05d}'
    for a in range(8):
        try:
            r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Range': f'bytes={s}-{e}'})
            d = opener.open(r, timeout=120).read()
            if len(d) == exp:
                open(pp, 'wb').write(d)
                return (i, 'OK', len(d))
            print(f'  p{i:05d} short {len(d)}/{exp} a{a}', flush=True)
        except Exception as ex:
            print(f'  p{i:05d} {str(ex)[:50]} a{a}', flush=True)
        time.sleep(3 * (a + 1))
    return (i, 'FAIL', 0)

missing = [i for i in range(nparts) if need(i)]
print(f'missing={len(missing)}', flush=True)
fails = []
with ThreadPoolExecutor(max_workers=workers) as ex:
    futs = [ex.submit(fetch, i) for i in missing]
    for fu in as_completed(futs):
        i, st, n = fu.result()
        if st != 'OK': fails.append(i)
if fails:
    print('FAILED parts:', fails, flush=True); sys.exit(1)
with open(out, 'wb') as fo:
    for i in range(nparts):
        fo.write(open(f'{pd}/p{i:05d}', 'rb').read())
got = os.path.getsize(out)
assert got == total, f'size {got}!={total}'
print(f'ASSEMBLED {out} {got} B', flush=True)
