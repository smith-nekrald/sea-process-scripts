#!/usr/bin/env python3

""" Image-related methods and utilities. """

# Author: Aliaksandr Nekrashevich
# E-mail: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2025

from collections import defaultdict
from cycler import cycler
import itertools

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib import lines
from matplotlib import markers


def prepare_monochrome_cycler() -> cycler:
    monochrome_cycler: cycler = (
            cycler('color', ['k'])
            * cycler('linestyle', ['-', '--', ':' ])
            * cycler('marker', ['^',',', '.'])
    )
    return monochrome_cycler

def configure_matplotlib() -> None:
    monochrome: cycler = prepare_monochrome_cycler()
    plt.rcParams['axes.grid'] = True
    plt.rcParams['axes.prop_cycle'] = monochrome
    plt.rcParams['axes.spines.top'] = False
    plt.rcParams['axes.spines.right'] = False
    plt.rcParams['axes.spines.bottom'] = False
    plt.rcParams['axes.spines.left'] = False

def prepare_bar_styles() -> itertools.cycle:
    # edgecolor='k', **next(bar_styles)
    bar_cycle: cycler = (
            cycler('hatch', ['\\\\', '///', '...', 'xxx', '+++', '--', '|||', '---', '\///', ])
            * cycler('color', 'w')
            *cycler('zorder', [10])
            )
    bar_styles: itertools.cycle = bar_cycle()
    return bar_styles
