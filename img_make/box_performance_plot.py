#!/usr/bin/env python3
""" Executable script for creating algorithm performance box plot. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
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
    description: str = "Creates performance box plot."
    return general_argument_parse(description)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Creates algorithm performance box plot.

    Args:
        args:  Namespace with parsed CLI arguments.
    """
    TRG_JSON: str = 'performance.json'
    summary: Dict[str, Any]; dataset_name: str; export_path: str
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        logging.error("Summary not found!")
        return

    profits: List[float] = list()
    spot_profits: List[float] = list()
    allotment_profits: List[float] = list()
    shipped_spot: List[float] = list()
    shipped_allotment: List[float] = list()
    empty_count: List[int] = list()
    booked_spot: List[float] = list()
    keys: List[str] = list()

    algo: str; stats: Dict[str, Any]
    for algo, stats in summary.items():
        algo = rename_algo(algo)
        idx: int; map_dict: Dict[str, Any]
        for idx, map_dict in stats.items():
            if "full_profit" in map_dict:
                profits.append(float(map_dict["full_profit"]))
                spot_profits.append(float(map_dict["spot_profit"]))
                allotment_profits.append(float(map_dict["allotment_profit"]))
                shipped_spot.append(float(map_dict["spot_market_containers"]))
                shipped_allotment.append(float(map_dict["allotment_market_containers"]))
                empty_count.append(int(map_dict["empty_container_sum"]))
                booked_spot.append(float(map_dict["bookings_spot"]))
                keys.append(algo)

    df: pd.DataFrame = pd.DataFrame.from_dict({
        'Total Profit': profits,
        'Algo': keys,
        'Spot Net Profit': spot_profits,
        'Spot Market Shipped': shipped_spot,
        'Allotment Market Shipped': shipped_allotment,
        'Empty Shipped': empty_count,
        'Total Booked Spot': booked_spot,
        'Allotment Net Profit': allotment_profits})

    fn_keys: List[str] = ['profits_{}.eps', 'spot_net_{}.eps', 'allotment_net_{}.eps',
                          'spot_shipped_{}.eps', 'allotment_shipped_{}.eps',
                          'empty_shipped_{}.eps', 'booked_spot_{}.eps']
    y_keys: List[str] = ['Total Profit', 'Spot Net Profit', 'Allotment Net Profit',
                         'Spot Market Shipped', 'Allotment Market Shipped',
                         'Empty Shipped', 'Total Booked Spot']

    fn: str; key_y: str
    for fn, key_y in zip(fn_keys, y_keys):
        ax: Any
        ax = sns.boxplot(x='Algo', y=key_y, data=df)
        ax = sns.swarmplot(x="Algo", y=key_y, data=df, color=".25")
        ax.set_title(key_y + " for " + make_dataset_title(dataset_name))
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, fn.format(dataset_name)))
        plt.clf()


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    config_seaborn(sns)
    args: argparse.Namespace = parse_arguments()
    main(args)

