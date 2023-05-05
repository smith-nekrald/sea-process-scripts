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
from img_utils import config_seaborn
from img_utils import read_summary
from img_utils import general_argument_parse
from img_utils import make_dataset_title


def parse_arguments():
    description = "Creates performance box plot."
    return general_argument_parse(description)


def main(args):
    TRG_JSON = 'performance.json'
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        print("Summary not found!")
        return
    profits, spot_profits, allotment_profits = [], [], []
    taken_spot, taken_allotment = [], []
    empty_count = []
    booked_spot = []
    keys = []
    for algo, stats in summary.items():
       algo = rename_algo(algo)
       for idx, map_dict in stats.items():
            if "full_profit" in map_dict:
                profits.append(float(map_dict["full_profit"]))
                spot_profits.append(float(map_dict["spot_profit"]))
                allotment_profits.append(
                    float(map_dict["allotment_profit"]))
                taken_spot.append(float(
                    map_dict["spot_market_containers"]))
                taken_allotment.append(float(
                    map_dict["allotment_market_containers"]))
                empty_count.append(int(
                    map_dict["empty_container_sum"]))
                booked_spot.append(float(
                    map_dict["bookings_spot"]))
                keys.append(algo)

    df = pd.DataFrame.from_dict({
        'Total Profit' : profits, 
        'Algo' : keys,
        'Spot Net Profit' : spot_profits, 
        'Spot Market Shipped' : taken_spot,
        'Allotment Market Shipped' : taken_allotment,
        'Empty Shipped' : empty_count,
        'Total Booked Spot' : booked_spot,
        'Allotment Net Profit' : allotment_profits})


    fn_keys = [
            'profits_{}.png', 
            'spot_net_{}.png', 
            'allotment_net_{}.png',
            'spot_shipped_{}.png',
            'allotment_shipped_{}.png',
            'empty_shipped_{}.png',
            'booked_spot_{}.png'
    ]
    y_keys =  [
            'Total Profit', 
            'Spot Net Profit', 
            'Allotment Net Profit',
            'Spot Market Shipped',
            'Allotment Market Shipped',
            'Empty Shipped',
            'Total Booked Spot'
    ]

    for fn, key_y in zip(fn_keys, y_keys):

        ax = sns.boxplot(x='Algo', y=key_y, data=df)
        ax = sns.swarmplot(x="Algo", y=key_y, data=df, color=".25")
        ax.set_title(key_y + " for " + make_dataset_title(dataset_name))

        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, 
            fn.format(dataset_name)))

        plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    args = parse_arguments()
    main(args)

