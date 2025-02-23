#!/usr/bin/env python3
""" Executable script. Creates plot comparing algorithm
behavior on a fixed single market data. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import Any
from typing import List
from typing import Optional
from collections import OrderedDict

import os
import argparse
import sys
import pathlib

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
        Namespace with parsed arguments.
    """
    description: str = "Creates plot comparing algo behavior on single market."
    return general_argument_parse(description)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point.  Creates plot comparing algorithm
    behavior on single market data.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    TRG_JSON: str = 'performance.json'
    summary: Dict[str, Any]; dataset_name: str; export_path: str
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        print("Summary not found!")
        return

    algo2full_profit: Dict[str, float] = OrderedDict()
    algo2allotment_profit: Dict[str, float] = OrderedDict()
    algo2spot_profit: Dict[str, float] = OrderedDict()
    algo2shipped_spot: Dict[str, float] = OrderedDict()
    algo2shipped_long: Dict[str, float] = OrderedDict()
    algo2shipped_empty: Dict[str, int] = OrderedDict()
    algo2booked_spot: Dict[str, float] = OrderedDict()
    algo2booked_long: Dict[str, float] = OrderedDict()
    algorithms: List[str] = list()

    algo: str; stats: Dict[str, Any]
    for algo, stats in summary.items():
        algo = rename_algo(algo)
        map_dict: Dict[str, Any] = stats["0"]
        assert "full_profit" in map_dict
        algo2full_profit[algo] = float(map_dict["full_profit"])
        algo2allotment_profit[algo] = float(map_dict["allotment_profit"])
        algo2spot_profit[algo] = float(map_dict["spot_profit"])
        algo2shipped_spot[algo] = float(map_dict["spot_market_containers"])
        algo2shipped_long[algo] = float(map_dict["allotment_market_containers"])
        algo2shipped_empty[algo] = int(map_dict["empty_container_sum"])
        algo2booked_spot[algo] = float(map_dict["bookings_spot"])
        algo2booked_long[algo] = float(map_dict["bookings_allotment"])
        algorithms.append(algo)

    storage_feed: List[List[Dict[str, Any]]] = [
        [algo2full_profit],
        [algo2allotment_profit, algo2spot_profit],
        [algo2shipped_spot, algo2shipped_long],
        [algo2booked_spot, algo2booked_long],
        [algo2shipped_empty],
        [algo2booked_spot, algo2shipped_spot],
        [algo2booked_long, algo2shipped_long]
    ]

    type_feed: List[List[str]] = [
        ["Full Profit"],
        ["Allotment Profit", "Spot Profit"],
        ["Shipped Spot", "Shipped Allotment"],
        ["Booked Spot", "Booked Allotment"],
        ["Shipped Empty"],
        ["Booked Spot", "Shipped Spot"],
        ["Booked Allotment", "Shipped Allotment"]
    ]

    save_templates: List[str] = [
        'full_profit_compare_{}.eps',
        'spot_vs_allotment_profit_{}.eps',
        'shipped_spot_vs_allotment_{}.eps',
        'booked_spot_vs_allotment_{}.eps',
        'empty_compare_{}.eps',
        'booked_vs_shipped_spot_{}.eps',
        'booked_vs_shipped_allotment_{}.eps'
    ]

    title_templates: List[str] = [
        'Full Profit \n {}',
        'Spot vs Allotment Profit \n {}',
        'Shipped Containers: Spot vs Allotment \n {}',
        'Booked Containers: Spot vs Allotment \n {}',
        'Empty Containers \n {}',
        'Spot Market: Booked vs Shipped \n {}',
        'Allotment Market: Booked vs Shipped \n {}'
    ]

    file_names: List[str] = [item.format(dataset_name) for item in save_templates]
    plot_titles: List[str] = [item.format(make_dataset_title(dataset_name))
                              for item in title_templates]
    scales: List[Optional[str]] = ['log', 'log', None, None, None, None, None ]

    title: str; scale: Optional[str]; eps: str;  types: List[str]; storages: List[Dict[str, Any]]
    for storages, types, eps, scale, title in zip(
            storage_feed, type_feed, file_names, scales, plot_titles):
        algo_list: List[str] = list()
        amount_list: List[Any] = list()
        type_list: List[str] = list()
        algo: str
        for algo in algorithms:
            stats: Dict[str, Any]; name: str
            for stats, name in zip(storages, types):
                algo_list.append(algo)
                type_list.append(name)
                amount_list.append(stats[algo])
        df: pd.DataFrame = pd.DataFrame.from_dict({
            'Algo': algo_list, 'Amount': amount_list, 'Type': type_list})
        ax: Any
        if len(types) > 1:
            ax = sns.barplot(x='Algo', y='Amount', hue='Type', data=df)
        else:
            ax = sns.barplot(x='Algo', y='Amount', data=df)
        if scale is not None:
            ax.set_yscale(scale)
        plt.title(title)
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, eps))
        plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    args: argparse.Namespace = parse_arguments()
    main(args)

