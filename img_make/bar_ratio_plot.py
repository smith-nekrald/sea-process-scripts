#!/usr/bin/env python3

""" Executable script to create bar plots for revenue ratios and fractions. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2025

from typing import Dict
from typing import Any
from typing import List

import os
import argparse
import logging
import pandas as pd
import sys
import pathlib

import seaborn as sns
import matplotlib.pyplot as plt

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))
    sys.path.append(str(_file_path.absolute().parent.parent.parent))

from process.img_make.img_utils import rename_algo
from process.img_make.img_utils import config_seaborn
from process.img_make.img_utils import read_summary
from process.img_make.img_utils import general_argument_parse
from process.img_make.img_utils import make_dataset_title


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Creates bar chart."
    return general_argument_parse(description)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Creates profit ratio and fraction bar charts.

    Args:
        args:  Namespace with parsed CLI arguments.
    """
    performance_json_name: str = 'performance.json'
    summary: Dict[str, Any]; dataset_name: str; export_path: str
    summary, dataset_name, export_path = read_summary(args, performance_json_name)
    if summary is None:
        logging.error("Summary not found!")
        return

    allotment_fraction: List[float] = list()
    spot_fraction: List[float] = list()
    allotment_to_spot_revenue_ratio: List[float] = list()
    spot_to_allotment_revenue_ratio: List[float] = list()
    keys: List[str] = list()

    algo: str; stats: Dict[str, Any]
    for algo, stats in summary.items():
        algo = rename_algo(algo)
        idx: int; map_dict: Dict[str, Any]
        for idx, map_dict in stats.items():
            if "spot_profit" in map_dict and "allotment_profit" in map_dict:
                spot_revenue: float = float(map_dict["spot_profit"])
                allotment_revenue: float = float(map_dict["allotment_profit"])
                allotment_to_spot_revenue_ratio.append(allotment_revenue / spot_revenue)
                spot_to_allotment_revenue_ratio.append(spot_revenue / allotment_revenue)
                allotment_fraction.append(allotment_revenue / (spot_revenue + allotment_revenue))
                spot_fraction.append(spot_revenue / (spot_revenue + allotment_revenue))
                algo_label: str = algo.replace("+", "\n")
                keys.append(algo_label)

    df: pd.DataFrame = pd.DataFrame.from_dict({
        'Algorithm': keys,
        'Revenue Net Declines, Allotment/Spot': allotment_to_spot_revenue_ratio,
        'Revenue Net Declines, Spot/Allotment': spot_to_allotment_revenue_ratio,
        'Revenue Net Declines, Allotment Fraction': allotment_fraction,
        'Revenue Net Declines, Spot Fraction': spot_fraction
    })
    fn_keys: List[str] = [
        'allotment_to_spot_revenue_ratio_{}.eps',
        'spot_to_allotment_revenue_ratio_{}.eps',
        'allotment_fraction_{}.eps',
        'spot_fraction_{}.eps'
    ]
    y_keys: List[str] = [
        'Revenue Net Declines, Allotment/Spot',
        'Revenue Net Declines, Spot/Allotment',
        'Revenue Net Declines, Allotment Fraction',
        'Revenue Net Declines, Spot Fraction'
    ]

    hatches: list[str] = ['-', '+', 'x', '\\', '*', 'o']
    algo_count: int = len(set(keys))
    sns.set_theme(style="white", font_scale=2.2)
    fn: str; key_y: str
    for fn, key_y in zip(fn_keys, y_keys):
        bar_plot: Any = sns.barplot(x='Algorithm', y=key_y, data=df)
        idx: int; bar: Any
        for idx, bar in enumerate(bar_plot.patches):
            assert algo_count < len(hatches)
            bar.set_edgecolor('black')
            bar.set_facecolor('white')
            bar.set_hatch(hatches[idx % algo_count])
        plt.gcf().set_size_inches(w=16.5, h=11.5)
        bar_plot.set_title(make_dataset_title(dataset_name) + " \n " + key_y)
        plt.savefig(os.path.join(export_path, fn.format(dataset_name)))
        plt.clf()


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    config_seaborn(sns)
    args: argparse.Namespace = parse_arguments()
    main(args)
