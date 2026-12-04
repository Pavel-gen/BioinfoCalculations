import sys, time, re, urllib.request, urllib.parse, glob, os, json
sys.stdout.reconfigure(encoding="utf-8")
BASE = r"C:\Users\Админ\Desktop\BioUniver\Shevcov_labs\01_Homology_Modeling"
OUT = os.path.join(BASE, "blast")
RIDS_FILE = os.path.join(OUT, "rids.json")
rids = json.load(open(RIDS_FILE)) if os.path.exists(RIDS_FILE) else {}
def put(seq):
    data = urllib.parse.urlencode({"CMD":"Put","PROGRAM":"blastp","DATABASE":"pdbaa","QUERY":seq,"HITLIST_SIZE":"20"}).encode()
    r = urllib.request.urlopen("https://blast.ncbi.nlm.nih.gov/Blast.cgi", data).read().decode()
    return re.search(r"RID = (\S+)", r).group(1)
def get(rid):
    url = f"https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID={rid}&FORMAT_TYPE=Tabular&ALIGNMENTS=20&DESCRIPTIONS=20&FORMAT_OBJECT=Alignment"
    return urllib.request.urlopen(url).read().decode()
files = sorted(glob.glob(os.path.join(BASE,"data","*.fasta")), key=lambda x:int(re.search(r'\d+',os.path.basename(x)).group()))
# фаза 1: отправить всё, чего нет
for f in files:
    name = os.path.splitext(os.path.basename(f))[0]
    of = os.path.join(OUT, name+"_blast.txt")
    if os.path.exists(of) and os.path.getsize(of)>2000: continue
    if name not in rids:
        rids[name] = put(open(f).read().strip())
        json.dump(rids, open(RIDS_FILE,"w"))
        print(name, "submitted", rids[name], flush=True)
        time.sleep(15)
# фаза 2: собирать результаты по кругу
pending = [os.path.splitext(os.path.basename(f))[0] for f in files
           if not (os.path.exists(os.path.join(OUT, os.path.splitext(os.path.basename(f))[0]+"_blast.txt")) and os.path.getsize(os.path.join(OUT, os.path.splitext(os.path.basename(f))[0]+"_blast.txt"))>2000)]
rounds = 0
while pending and rounds < 60:
    rounds += 1
    for name in list(pending):
        try:
            res = get(rids[name])
        except Exception as e:
            print(name, "err", e, flush=True); continue
        if "Status=WAITING" in res:
            print(name, "waiting...", flush=True)
        elif "Status=UNKNOWN" in res:
            print(name, "RID expired, resubmit", flush=True)
            del rids[name]; json.dump(rids, open(RIDS_FILE,"w"))
            f = os.path.join(BASE,"data",name+".fasta")
            rids[name] = put(open(f).read().strip()); json.dump(rids, open(RIDS_FILE,"w"))
            time.sleep(15)
        else:
            open(os.path.join(OUT, name+"_blast.txt"),"w").write(res)
            pending.remove(name)
            print(name, "SAVED", len(res), flush=True)
        time.sleep(8)
    if pending: time.sleep(60)
print("ALL DONE, missing:", pending)
