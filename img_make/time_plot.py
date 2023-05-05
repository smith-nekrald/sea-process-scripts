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
from img_utils import make_dataset_title
from img_utils import general_argument_parse

import pdb


def parse_arguments():
    description = "Creates average time bar plot."
    return general_argument_parse(description)


def main(args):
    TRG_JSON = 'time.json'
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        print("Summary not found!")
        return

    info = summary["mean_time"]
    algos, times = [], []
    for algo, minutes in info.items():
        algo = rename_algo(algo)
        algos.append(algo)
        times.append(float(minutes))
    df = pd.DataFrame.from_dict({
        'Algo' : algos,
        'Time (minutes)' : times
    })

    ax = sns.barplot(y='Time (minutes)', x='Algo', data=df)
    ax.set_yscale('log')
    plt.gcf().set_size_inches(14.7, 9.27)
    plt.title('Time Consumption \n {}'.format(make_dataset_title(dataset_name)))
    template = "time_{}.png"
    plt.savefig(os.path.join(export_path, 
        template.format(dataset_name)))
    plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    args = parse_arguments()
    main(args)

