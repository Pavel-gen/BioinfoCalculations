import sys, os, glob, re, urllib.request, ssl
sys.stdout.reconfigure(encoding="utf-8")
from Bio.PDB import PDBParser, CEAligner, MMCIFParser
import warnings
warnings.filterwarnings("ignore")

ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE = r"C:\Users\Админ\Desktop\BioUniver\Shevcov_labs\01_Homology_Modeling"
TPL = os.path.join(BASE, "templates")
os.makedirs(TPL, exist_ok=True)

# карта: последовательность -> (PDB, цепь)
hits = {
 "s1":("1R4F","A"),"s2":("3TKB","A"),"s3":("1GXY","A"),"s4":("1ISF","A"),
 "s5":("4MHX","A"),"s6":("1ZGG","A"),"s7":("3G8G","A"),"s8":("1ORB","A"),
 "s9":("8SKS","A"),"s10":("2JI1","A"),"s11":("8SMR","J"),"s12":("2WSD","A"),
 "s13":("9ONM","A"),"s14":("1H2A","L"),"s15":("2XR8","B"),
}

# скачать шаблоны
for pid, ch in set(hits.values()):
    f = os.path.join(TPL, pid.lower()+".cif")
    if not os.path.exists(f):
        try:
            urllib.request.urlretrieve(f"https://files.rcsb.org/download/{pid}.cif", f)
            print("downloaded", pid)
        except Exception as e:
            print("DL ERR", pid, e)

parser_cif = MMCIFParser(QUIET=True)
parser_pdb = PDBParser(QUIET=True)
aligner = CEAligner()
results = []
for name in sorted(hits, key=lambda x:int(re.search(r"\d+",x).group())):
    pid, ch = hits[name]
    model_f = os.path.join(BASE, "models", f"{name}_esmfold.pdb")
    tpl_f = os.path.join(TPL, pid.lower()+".cif")
    if not (os.path.exists(model_f) and os.path.exists(tpl_f)):
        print(name, "нет модели или шаблона"); continue
    try:
        s_ref = parser_cif.get_structure("ref", tpl_f)
        s_mod = parser_pdb.get_structure("mod", model_f)
        ref_chain = s_ref[0][ch]
        mod_chain = list(s_mod[0].get_chains())[0]
        aligner.set_reference(ref_chain)
        aligner.align(mod_chain, transform=False)
        results.append((name, pid, aligner.rmsd))
        print(f"{name}: {pid}_{ch}  RMSD={aligner.rmsd:.2f} Å")
    except Exception as e:
        print(name, "ERR", e)
open(os.path.join(BASE, "model_rmsd.txt"), "w").write(
    "\n".join(f"{n}\t{p}\t{r:.2f}" for n, p, r in results))
print("COMPARE DONE")
