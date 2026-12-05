import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

def read_xvg(fn):
    data = []
    for l in open(fn):
        if l.startswith(("#", "@")) or not l.strip():
            continue
        data.append([float(x) for x in l.split()])
    return np.array(data)

os.makedirs("plots", exist_ok=True)

# RMSD
plt.figure(figsize=(7,4))
for name, lbl in [("results/md/crd-wt_rmsd.xvg","WT"),("results/md/crd-mut_rmsd.xvg","Мутант (K11A, E12K, W14A)")]:
    d = read_xvg(name)
    plt.plot(d[:,0], d[:,1], label=lbl, lw=1)
plt.xlabel("Время, нс"); plt.ylabel("RMSD (Cα), нм"); plt.legend(); plt.title("Лаба 2: RMSD харибдотоксина")
plt.tight_layout(); plt.savefig("plots/md_rmsd.png", dpi=150); plt.close()

# RMSF
plt.figure(figsize=(7,4))
for name, lbl in [("results/md/crd-wt_rmsf.xvg","WT"),("results/md/crd-mut_rmsf.xvg","Мутант")]:
    d = read_xvg(name)
    plt.plot(d[:,0], d[:,1], label=lbl, lw=1)
plt.xlabel("Остаток"); plt.ylabel("RMSF, нм"); plt.legend(); plt.title("Лаба 2: RMSF по остаткам")
plt.tight_layout(); plt.savefig("plots/md_rmsf.png", dpi=150); plt.close()

# Gyrate
plt.figure(figsize=(7,4))
for name, lbl in [("results/md/crd-wt_gyrate.xvg","WT"),("results/md/crd-mut_gyrate.xvg","Мутант")]:
    d = read_xvg(name)
    plt.plot(np.arange(len(d)), d[:,1], label=lbl, lw=1)
plt.xlabel("Кадр"); plt.ylabel("Rg, нм"); plt.legend(); plt.title("Лаба 2: радиус инерции")
plt.tight_layout(); plt.savefig("plots/md_gyrate.png", dpi=150); plt.close()

# Hbonds
fig, axes = plt.subplots(1,2, figsize=(11,4), sharey=False)
for ax, suf, ttl in [(axes[0],"hbond_PP","Protein–Protein"),(axes[1],"hbond_PW","Protein–Water")]:
    for name, lbl in [(f"results/md/crd-wt_{suf}.xvg","WT"),(f"results/md/crd-mut_{suf}.xvg","Мутант")]:
        d = read_xvg(name)
        ax.plot(d[:,0], d[:,1], label=lbl, lw=1)
    ax.set_xlabel("Время, нс"); ax.set_ylabel("Число H-связей"); ax.legend(); ax.set_title(ttl)
fig.suptitle("Лаба 2: водородные связи")
plt.tight_layout(); plt.savefig("plots/md_hbond.png", dpi=150); plt.close()

# DSSP: count of secondary structure per frame (columns = residues, codes)
for tag in ["crd-wt","crd-mut"]:
    rows=[]
    for l in open(f"results/md/{tag}_dssp.dat"):
        if l.startswith(("#","@")) or not l.strip():
            continue
        rows.append(l.rstrip("\n"))
# parse: gmx dssp .dat has label lines then data lines with SS strings
# simpler: count H/E/C letters per frame line
def count_ss(tag):
    counts={"H":[], "E":[], "C":[], "other":[]}
    for l in open(f"results/md/{tag}_dssp.dat"):
        if l.startswith(("#","@")) or not l.strip():
            continue
        # data lines: time followed by SS string without spaces? check format
        parts=l.split()
        if len(parts)>=2:
            ss=parts[-1]
            counts["H"].append(ss.count("H")); counts["E"].append(ss.count("E"))
            counts["C"].append(ss.count("C")+ss.count("~"))
    return counts
try:
    plt.figure(figsize=(7,4))
    for tag,lbl in [("crd-wt","WT"),("crd-mut","Мутант")]:
        c=count_ss(tag)
        if c["H"]:
            plt.plot(c["H"], label=lbl+" α-спираль", lw=1)
    plt.xlabel("Кадр"); plt.ylabel("Остатков в α-спирали"); plt.legend(); plt.title("Лаба 2: DSSP")
    plt.tight_layout(); plt.savefig("plots/md_dssp.png", dpi=150); plt.close()
    print("dssp plot ok")
except Exception as e:
    print("dssp plot skipped:", e)

# DNA PMF
d = read_xvg("results/dna/profile.xvg")
mask = (d[:,1]==0.0) & (np.arange(len(d))>0)
d[mask,1] = np.nan
plt.figure(figsize=(7,4))
plt.plot(d[:,0], d[:,1], lw=1.5, color="darkred")
plt.xlabel("Расстояние между цепями, нм"); plt.ylabel("PMF, кДж/моль")
plt.title("Лаба 5: PMF разделения цепей poly(dA)·poly(dT)")
plt.tight_layout(); plt.savefig("plots/dna_pmf.png", dpi=150); plt.close()
print("all plots done")
