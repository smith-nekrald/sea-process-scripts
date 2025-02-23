#!/usr/bin/env python3
""" Executable script for gradient method convergence plots."""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import Any
from typing import List

import os
import argparse
import sys
import pathlib
import logging

import seaborn as sns
import matplotlib.pyplot as plt

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))
    sys.path.append(str(_file_path.absolute().parent.parent))

from process.img_make.img_utils import read_summary
from process.img_make.img_utils import config_seaborn
from process.img_make.img_utils import general_argument_parse
from process.img_make.img_utils import make_dataset_title


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Creates convergence plots for gradient methods."
    return general_argument_parse(description)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Creates convergence plots for gradient methods.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    TRG_JSON: str = 'gm_stats.json'
    summary: Dict[str, Any]; dataset_name: str; export_path: str
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        logging.error("Summary file not found!")
        return
    algos: List[str] = list()
    bests: List[Any] = list()
    vals: List[Any] = list()
    steps: List[Any] = list()

    algo: str; data: Dict[str, Any]
    for algo, data in summary.items():
        algos.append(algo)
        keys: List[str] = ["current_best", "yk_value", "current_value", "Lk_value", "Lk"]
        targets: List[List[Any]] = [bests, vals, vals, steps, steps]
        key: str; targ: List[Any]
        for key, targ in zip(keys, targets):
            if key in data:
                targ.append(data[key])

    array: List[Any]
    for array in steps:
        idx: int; item: Any
        for idx, item in enumerate(array):
            array[idx] = 1. / item

    goals: List[List[Any]] = [bests, vals, steps]
    names: List[str] = ["Best Value", "Current Value", "Step Size"]
    files: List[str] = ["best_value_{}.eps", "current_value_{}.eps", "step_size_{}.eps"]

    target: List[Any]; title: str; template: str
    for target, title, template in zip(goals, names, files):
        idx: int
        for idx in range(len(algos)):
            plt.semilogy(target[idx], label = algos[idx])
        plt.legend()
        plt.title("Gradient Method {}: \n".format(title) + make_dataset_title(dataset_name))
        plt.xlabel("Iteration")
        plt.ylabel(title)
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, template.format(dataset_name)))
        plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    logging.basicConfig(level=logging.DEBUG)
    args: argparse.Namespace = parse_arguments()
    main(args)
