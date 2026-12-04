#!/bin/bash

i=$1

# Add hydrogens
obabel $i -O $i -h
# generate 3D structure
obabel $i -O $i --gen3d
# minimize energy
obminimize -ff MMFF94 -n 1000 $i
# convert to mol2
obabel ${i} -omol2 -O ${i/.sdf/.mol2}
# convert to pdbqt
obabel ${i/.sdf/.mol2} -opdbqt -O ${i/.sdf/.pdbqt}


