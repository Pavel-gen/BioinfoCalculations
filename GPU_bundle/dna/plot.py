#!/usr/bin/env python3

import numpy as np
import matplotlib.pyplot as plt

profile = np.loadtxt("profile.xvg", comments=["@", "#"])
histo = np.loadtxt("histo.xvg", comments=["@", "#"])

_, ni =  histo.shape

fig, axs = plt.subplots(2)

axs[0].plot(profile[:,0], profile[:,1])
for  i in range(1,ni):
    axs[1].plot(histo[:,0], histo[:,i])

plt.show()

