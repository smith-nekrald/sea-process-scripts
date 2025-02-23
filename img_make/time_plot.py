#!/usr/bin/env python3
""" Creates average execution time bar plot. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import Any
from typing import List

import os
import sys
import pathlib
import argparse
import logging

import pandas as pd

import seaborn as sns
import matplotlib.pyplot as plt

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))
    sys.path.append(str(_file_path.absolute().parent.parent.parent))

from process.img_make.img_utils import rename_algo
from process.img_make.img_utils import read_summary
from process.img_make.img_utils import config_seaborn
from process.img_make.img_utils import make_dataset_title
from process.img_make.img_utils import general_argument_parse


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Creates average time bar plot."
    return general_argument_parse(description)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Creates average algorithm time bar plot.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    TRG_JSON: str = 'time.json'
    summary: Dict[str, Any]; dataset_name: str; export_path: str
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        logging.error("Summary not found!")
        return
    info: Dict[str, Any] = summary["mean_time"]
    algos: List[str]; times: List[float]
    algos, times = list(), list()
    algo: str; minutes: Any
    for algo, minutes in info.items():
        algo: str = rename_algo(algo)
        algos.append(algo)
        times.append(float(minutes))
    df: pd.DataFrame = pd.DataFrame.from_dict({'Algo': algos, 'Time (minutes)': times})
    ax: Any = sns.barplot(y='Time (minutes)', x='Algo', data=df)
    ax.set_yscale('log')
    plt.gcf().set_size_inches(14.7, 9.27)
    plt.title('Time Consumption \n {}'.format(make_dataset_title(dataset_name)))
    template: str = "time_{}.eps"
    plt.savefig(os.path.join(export_path, template.format(dataset_name)))
    plt.clf()


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    config_seaborn(sns)
    args: argparse.Namespace = parse_arguments()
    main(args)

