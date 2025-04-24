#!/usr/bin/env python3

""" Executable script to create bar plots for revenue ratios and fractions.
Also computes corresponding coefficients of variation and saves them to JSON files.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2025

from typing import Dict
from typing import Any
from typing import List
from typing import TextIO
from typing import Union
from typing import Tuple
from typing import Set
from collections import defaultdict

import os
import argparse
import logging
import pandas as pd
import sys
import pathlib
import json

import seaborn as sns
import numpy as np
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

    algo2allotment_fraction: Dict[str, List[float]] = defaultdict(list)
    algo2spot_fraction: Dict[str, List[float]] = defaultdict(list)
    algo2spot_revenue_ratio: Dict[str, List[float]] = defaultdict(list)
    algo2allotment_revenue_ratio: Dict[str, List[float]] = defaultdict(list)

    algo_dict_keys: Set[str] = set()
    algo: str; stats: Dict[str, Any]
    for algo, stats in summary.items():
        algo = rename_algo(algo)
        algo_dict_keys.add(algo)
        idx: int; map_dict: Dict[str, Any]
        for idx, map_dict in stats.items():
            if "spot_profit" in map_dict and "allotment_profit" in map_dict:
                spot_revenue: float = float(map_dict["spot_profit"])
                allotment_revenue: float = float(map_dict["allotment_profit"])
                allotment_to_spot_revenue_ratio.append(allotment_revenue / spot_revenue)
                algo2allotment_revenue_ratio[algo].append(allotment_revenue / spot_revenue)
                spot_to_allotment_revenue_ratio.append(spot_revenue / allotment_revenue)
                algo2spot_revenue_ratio[algo].append(spot_revenue / allotment_revenue)
                allotment_fraction.append(allotment_revenue / (spot_revenue + allotment_revenue))
                algo2allotment_fraction[algo].append(allotment_revenue / (spot_revenue + allotment_revenue))
                spot_fraction.append(spot_revenue / (spot_revenue + allotment_revenue))
                algo2spot_fraction[algo].append(spot_revenue / (spot_revenue + allotment_revenue))
                algo_label: str = algo.replace("+", "\n")
                keys.append(algo_label)


    algo_count: int = len(set(keys))
    df: pd.DataFrame; fn_keys: List[str]; y_keys: List[str]
    df, fn_keys, y_keys = prepare_plot_data(
        keys, allotment_to_spot_revenue_ratio, spot_to_allotment_revenue_ratio, allotment_fraction, spot_fraction)
    prepare_barplots(df, dataset_name, export_path, fn_keys, y_keys, algo_count)
    prepare_variation_coefficients(
        dataset_name, export_path, list(algo_dict_keys), algo2allotment_revenue_ratio,
        algo2spot_revenue_ratio, algo2allotment_fraction, algo2spot_fraction)


def prepare_plot_data(algo_labels: list[str],
                      allotment_to_spot_revenue_ratio,
                      spot_to_allotment_revenue_ratio,
                      allotment_fraction,
                      spot_fraction) -> Tuple[pd.DataFrame, List[str], List[str]]:
    """ Prepares data for visualizations.

    Args:
        algo_labels: List with algorithm names.
        allotment_to_spot_revenue_ratio:  List with corresponding allotment to spot revenue ratios.
        spot_to_allotment_revenue_ratio:  List with corresponding spot to allotment revenue ratios.
        allotment_fraction: List with corresponding allotment revenue fractions.
        spot_fraction:  List with corresponding spot revenue fractions.

    Returns:
        Tuple with three elements. The first is the dataframe having data for bar plot,
        the second is a list with file names for saving the plots, and the third is a list
        image titles and labels for Y axis.
    """
    df: pd.DataFrame = pd.DataFrame.from_dict({
        'Algorithm': algo_labels,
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
    return df, fn_keys, y_keys


def prepare_variation_coefficients(
        dataset_name: str, export_path: str, algo_list: List[float],
        algo2allotment_revenue_ratio: Dict[str, List[float]],
        algo2spot_revenue_ratio: Dict[str, List[float]],
        algo2allotment_fraction: Dict[str, List[float]],
        algo2spot_fraction: Dict[str, List[float]]) -> None:
    """ Prepares coefficients of variations and exports them to JSON files.

    Args:
        dataset_name: The name of the data instance.
        export_path: Path to the export location.
        algo_list: List with dictionary keys representing algorithm names.
        algo2allotment_revenue_ratio: Maps algorithm names to corresponding allotment to spot revenue ratios.
        algo2spot_revenue_ratio: Maps algorithm names to corresponding spot to allotment revenue ratios.
        algo2allotment_fraction: Maps algorithm names to corresponding allotment revenue fractions.
        algo2spot_fraction: Maps algorithm names to corresponding spot revenue fractions.
    """
    json_file_names: List[str] = [
        "cv_allotment_to_spot_{}.json", "cv_spot_to_allotment_{}.json",
        "cv_allotment_fraction_{}.json", "cv_spot_fraction_{}.json"
    ]
    corresponding_data: List[Dict[str, List[float]]] = [
        algo2allotment_revenue_ratio, algo2spot_revenue_ratio,
        algo2allotment_fraction, algo2spot_fraction
    ]
    json_name: str; data_dict: Dict[str, List[float]]
    for json_name, data_dict in zip(json_file_names, corresponding_data):
        stats_dict: Dict[str, float] = dict()
        algo_name: str
        for algo_name in algo_list:
            measurements: List[float] = data_dict[algo_name]
            std: float = float(np.std(measurements))
            average: float = float(np.mean(measurements))
            stats_dict[algo_name] = std / average
        json_file: Union[TextIO | Any]
        with open(os.path.join(export_path, json_name.format(dataset_name)), 'w') as json_file:
            json.dump(stats_dict, json_file, indent=4)


def prepare_barplots(df: pd.DataFrame, dataset_name: str, export_path: str,
                     fn_keys: list[str], y_keys: list[str],  algo_count: int) -> None:
    """ Creates bar plots for revenue ratios and fractions, and saves them to EPS format.

    Args:
        df: Dataframe with data for bar plots.
        dataset_name:  The name of the data instance.
        export_path: Path to the export location.
        fn_keys: List with file names for saving the plots.
        y_keys: List with image titles and labels for Y axis.
        algo_count: Number of different algorithms.
    """
    hatches: list[str] = ['-', '+', 'x', '\\', '*', 'o']
    sns.set_theme(style="white", font_scale=3)
    fn: str; key_y: str
    for fn, key_y in zip(fn_keys, y_keys):
        bar_plot: Any = sns.barplot(x='Algorithm', y=key_y, data=df)
        idx: int; bar: Any
        for idx, bar in enumerate(bar_plot.patches):
            assert algo_count < len(hatches)
            bar.set_edgecolor('black')
            bar.set_facecolor('white')
            bar.set_hatch(hatches[idx % algo_count])
        plt.gcf().set_size_inches(w=18.5, h=16.5)
        bar_plot.set_title(make_dataset_title(dataset_name) + " \n " + key_y)
        plt.savefig(os.path.join(export_path, fn.format(dataset_name)))
        plt.clf()


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    config_seaborn(sns)
    args: argparse.Namespace = parse_arguments()
    main(args)
