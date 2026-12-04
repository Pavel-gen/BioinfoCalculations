import sys, math

def atoms_pdb(path):
    out = []
    for line in open(path, errors="ignore"):
        if line.startswith(("ATOM", "HETATM")):
            elem = line[76:78].strip() or line[12:16].strip()[0]
            if elem.upper() == "H":
                continue
            out.append((float(line[30:38]), float(line[38:46]), float(line[46:54])))
    return out

def atoms_pdbqt(path, model=1):
    out, cur = [], []
    for line in open(path, errors="ignore"):
        if line.startswith("MODEL"):
            cur = []
        elif line.startswith(("ATOM", "HETATM")):
            parts = line.split()
            if parts[-1].upper().startswith("H"):
                continue
            cur.append((float(line[30:38]), float(line[38:46]), float(line[46:54])))
        elif line.startswith("ENDMDL"):
            out.append(cur)
    return out[model-1] if out else atoms_pdb(path)

a = atoms_pdb(sys.argv[1])
b = atoms_pdbqt(sys.argv[2])
n = min(len(a), len(b))
if n == 0:
    print("RMSD: невозможно посчитать (нет атомов)"); sys.exit(1)
d2 = sum((a[i][0]-b[i][0])**2 + (a[i][1]-b[i][1])**2 + (a[i][2]-b[i][2])**2 for i in range(n)) / n
print(f"RMSD (первые {n} тяжёлых атомов, без выравнивания) = {math.sqrt(d2):.3f} Å")
