import glob, os, re

os.chdir(r"/work/05_DNA_interaction_energy/data/dna-umbrella")
# Находим itp-файлы цепей и правим POSRES -> POSRES_A / POSRES_B
for f in glob.glob("*.itp"):
    txt = open(f).read()
    if "POSRES" not in txt:
        continue
    # определяем цепь по имени файла: chain_A -> A, chain_B -> B
    m = re.search(r"chain_?([AB])", f, re.I)
    suffix = "_" + m.group(1).upper() if m else "_A"
    new = re.sub(r"#ifdef POSRES\b", "#ifdef POSRES" + suffix, txt)
    if new != txt:
        open(f, "w").write(new)
        print(f, "-> POSRES" + suffix)
# в pr.mdp define уже должен включать POSRES_A и POSRES_B
pr = open("pr.mdp").read()
if "POSRES_A" not in pr:
    pr = re.sub(r"define\s*=.*", "define = -DPOSRES_A -DPOSRES_B", pr)
    open("pr.mdp", "w").write(pr)
    print("pr.mdp: define = -DPOSRES_A -DPOSRES_B")
