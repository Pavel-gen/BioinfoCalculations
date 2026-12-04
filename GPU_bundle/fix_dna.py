import sys

# NAB уже называет остатки DA/DT/DC/DG. Удаляем P, OP1, OP2 у первого остатка каждой цепи.
lines = open(sys.argv[1]).read().splitlines()
atoms = [l for l in lines if l.startswith(("ATOM", "HETATM"))]
first_of_chain = {}
for l in atoms:
    chain = l[21]
    resseq = l[22:26]
    key = chain
    if key not in first_of_chain:
        first_of_chain[key] = resseq

out = []
removed = 0
for l in lines:
    if l.startswith(("ATOM", "HETATM")):
        chain, resseq = l[21], l[22:26]
        aname = l[12:16].strip()
        if first_of_chain.get(chain) == resseq and aname in ("P", "OP1", "OP2"):
            removed += 1
            continue
    out.append(l)
open(sys.argv[2], "w").write("\n".join(out) + "\n")
print(f"removed {removed} atoms (P/OP1/OP2 первых остатков), chains: {first_of_chain}")
