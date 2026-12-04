import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os, re

BASE = "/work/02_Molecular_Dynamics/data/md-tutor"
OUT = "/work/02_Molecular_Dynamics/results"
os.makedirs(OUT, exist_ok=True)

def read_xvg(path):
    xs, ys = [], []
    for line in open(path):
        if line.startswith(("@", "#")):
            continue
        p = line.split()
        if len(p) >= 2:
            xs.append(float(p[0])); ys.append(float(p[1]))
    return np.array(xs), np.array(ys)

def plot2(fw, fm, title, xl, yl, fname, labels=("WT", "MUT")):
    plt.figure(figsize=(8, 4.5))
    try:
        x, y = read_xvg(fw); plt.plot(x, y, label=labels[0], lw=1)
    except Exception as e: print("skip wt", fname, e)
    try:
        x, y = read_xvg(fm); plt.plot(x, y, label=labels[1], lw=1)
    except Exception as e: print("skip mut", fname, e)
    plt.xlabel(xl); plt.ylabel(yl); plt.title(title); plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(OUT, fname), dpi=150); plt.close()
    print("saved", fname)

wt = os.path.join(BASE, "crd-wt", "crd-wt")
mu = os.path.join(BASE, "crd-mut", "crd-mut")

plot2(wt+"_rmsd.xvg", mu+"_rmsd.xvg", "RMSD Cα, 10 нс", "Время, нс", "RMSD, нм", "rmsd.png")
plot2(wt+"_rmsf.xvg", mu+"_rmsf.xvg", "RMSF по остаткам", "Остаток", "RMSF, нм", "rmsf.png")
plot2(wt+"_gyrate.xvg", mu+"_gyrate.xvg", "Радиус инерции", "Время, пс", "Rg, нм", "gyrate.png")
plot2(wt+"_hbond_PP.xvg", mu+"_hbond_PP.xvg", "H-связи белок-белок", "Время, нс", "Число H-связей", "hbond_pp.png")
plot2(wt+"_hbond_PW.xvg", mu+"_hbond_PW.xvg", "H-связи белок-вода", "Время, нс", "Число H-связей", "hbond_pw.png")

# средние значения для отчёта
with open(os.path.join(OUT, "summary.txt"), "w") as f:
    for name, path in [("RMSD_wt", wt+"_rmsd.xvg"), ("RMSD_mut", mu+"_rmsd.xvg"),
                       ("Rg_wt", wt+"_gyrate.xvg"), ("Rg_mut", mu+"_gyrate.xvg"),
                       ("HB_PP_wt", wt+"_hbond_PP.xvg"), ("HB_PP_mut", mu+"_hbond_PP.xvg"),
                       ("HB_PW_wt", wt+"_hbond_PW.xvg"), ("HB_PW_mut", mu+"_hbond_PW.xvg")]:
        try:
            x, y = read_xvg(path)
            f.write(f"{name}: mean={y.mean():.4f} std={y.std():.4f}\n")
        except Exception as e:
            f.write(f"{name}: ERROR {e}\n")
print("done")
