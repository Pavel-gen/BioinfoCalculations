from pdbfixer import PDBFixer
from openmm.app import PDBFile

# 3 точечные замены харибдотоксина: K11A, E12K, W14A (нумерация PDB)
muts = ["LYS-11-ALA", "GLU-12-LYS", "TRP-14-ALA"]
fixer = PDBFixer(filename="/work/02_Molecular_Dynamics/data/md-tutor/crd-wt.pdb")
fixer.applyMutations(muts, "A")
fixer.findMissingResidues()
fixer.findMissingAtoms()
fixer.addMissingAtoms()
with open("/work/02_Molecular_Dynamics/data/md-tutor/crd-mut.pdb", "w") as f:
    PDBFile.writeFile(fixer.topology, fixer.positions, f, keepIds=True)
print("mutant saved:", ", ".join(muts))
