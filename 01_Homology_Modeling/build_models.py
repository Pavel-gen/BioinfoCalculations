import sys, os, glob, re, urllib.request, time
sys.stdout.reconfigure(encoding="utf-8")
BASE = r"C:\Users\Админ\Desktop\BioUniver\Shevcov_labs\01_Homology_Modeling"
OUT = os.path.join(BASE, "models")
os.makedirs(OUT, exist_ok=True)

files = sorted(glob.glob(os.path.join(BASE, "data", "*.fasta")),
               key=lambda x: int(re.search(r"\d+", os.path.basename(x)).group()))
for f in files:
    name = os.path.splitext(os.path.basename(f))[0]
    of = os.path.join(OUT, name + "_esmfold.pdb")
    if os.path.exists(of) and os.path.getsize(of) > 1000:
        continue
    seq = "".join(l.strip() for l in open(f) if not l.startswith(">"))
    if len(seq) > 400:
        print(name, "слишком длинная для API:", len(seq)); continue
    url = "https://api.esmatlas.com/foldSequence/v1/pdb/"
    try:
        req = urllib.request.Request(url, data=seq.encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
        pdb = urllib.request.urlopen(req, timeout=1200).read().decode()
        open(of, "w").write(pdb)
        print(name, "model saved", len(pdb), flush=True)
    except Exception as e:
        time.sleep(30)
        try:
            req = urllib.request.Request(url, data=seq.encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
            pdb = urllib.request.urlopen(req, timeout=1200).read().decode()
            open(of, "w").write(pdb)
            print(name, "model saved (retry)", len(pdb), flush=True)
            continue
        except Exception as e2:
            pass
        print(name, "ERROR", e, flush=True)
    time.sleep(5)
print("MODELS DONE")
