import os
import random
import shutil

ligs = os.listdir("ligs")
ligs100 = random.sample(ligs, 100)

os.mkdir("ligs100")

for lig in ligs100:
    shutil.copy("ligs/" + lig, "ligs100")
    
os.mkdir("results100")

