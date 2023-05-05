#!/usr/bin/env python3
import os
import sys
import json
import argparse

import numpy as np
import pandas as pd

import seaborn as sns
import matplotlib.pyplot as plt

from collections import OrderedDict

from img_utils import rename_algo
from img_utils import read_summary 
from img_utils import config_seaborn
from img_utils import general_argument_parse
from img_utils import make_dataset_title


def parse_arguments():
    description = "Creates plots for gradient methods."
    return general_argument_parse(description)


def main(args):
    TRG_JSON = 'gm_stats.json'
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        print("Summary file not found!")
        return
    algos = []
    bests = [] # "current_best"
    vals  = [] # "yk_value" , "current_value"
    steps = [] # "Lk_value" , "Lk"

    for algo, data in summary.items():
        algos.append(algo)
        keys = ["current_best", "yk_value", 
                "current_value", "Lk_value", "Lk"]
        targets = [bests, vals, vals, steps, steps]
        for key, targ in zip(keys, targets):
            if key in data:
                targ.append(data[key])
    for array in steps:
        for idx, item in enumerate(array):
            array[idx] = 1. / item

    goals = [bests, vals, steps]
    names = ["Best Value", "Current Value", "Step Size"]
    files = ["best_value_{}.png", "current_value_{}.png", "step_size_{}.png"]
    for target, title, template in zip(goals, names, files):
        for idx in range(len(algos)):
            plt.semilogy(target[idx], label = algos[idx])
        plt.legend()
        plt.title("Gradient Method {}: \n".format(title) 
                + make_dataset_title(dataset_name))
        plt.xlabel("Iteration")
        plt.ylabel(title)
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, 
            template.format(dataset_name)))
        plt.clf()

 
if __name__ == '__main__':
    config_seaborn(sns)
    args = parse_arguments()
    main(args)

