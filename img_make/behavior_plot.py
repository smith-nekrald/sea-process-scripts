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
    description = "Creates plot comparing algo behavior on single market."
    return general_argument_parse(description)

def main(args):
    TRG_JSON = 'performance.json'
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)
    if summary is None:
        print("Summary not found!")
        return

    algo2full_profit = OrderedDict()

    algo2allotment_profit = OrderedDict()
    algo2spot_profit = OrderedDict()

    algo2taken_spot = OrderedDict()
    algo2taken_long = OrderedDict()

    algo2taken_empty = OrderedDict()

    algo2booked_spot = OrderedDict()
    algo2booked_long = OrderedDict()

    algorithms = []

    for algo, stats in summary.items():
        algo = rename_algo(algo)
        map_dict = stats["0"]
        assert "full_profit" in map_dict
        algo2full_profit[algo] = float(map_dict["full_profit"])

        algo2allotment_profit[algo] = float(map_dict["allotment_profit"])
        algo2spot_profit[algo] = float(map_dict["spot_profit"])

        algo2taken_spot[algo] = float(map_dict["spot_market_containers"])
        algo2taken_long[algo] = float(
               map_dict["allotment_market_containers"])
       
        algo2taken_empty[algo] = int(map_dict["empty_container_sum"])

        algo2booked_spot[algo] = float(map_dict["bookings_spot"])
        algo2booked_long[algo] = float(map_dict["bookings_allotment"])
        algorithms.append(algo)

    storage_feed = [
        [algo2full_profit],
        [algo2allotment_profit, algo2spot_profit],
        [algo2taken_spot, algo2taken_long],
        [algo2booked_spot, algo2booked_long],
        [algo2taken_empty],
        [algo2booked_spot, algo2taken_spot],
        [algo2booked_long, algo2taken_long]
    ]

    type_feed = [
        ["Full Profit"],
        ["Allotment Profit", "Spot Profit"],
        ["Taken Spot", "Taken Allotment"],
        ["Booked Spot", "Booked Allotment"],
        ["Taken Empty"],
        ["Booked Spot", "Taken Spot"],
        ["Booked Allotment", "Taken Allotment"]
    ]

    save_templates = [
        'full_profit_compare_{}.png',
        'spot_vs_allotment_profit_{}.png',
        'taken_spot_vs_allotment_{}.png',
        'booked_spot_vs_allotment_{}.png',
        'empty_compare_{}.png',
        'booked_vs_taken_spot_{}.png',
        'booked_vs_taken_allotment_{}.png'
    ]

    title_templates = [
        'Full Profit \n {}',
        'Spot vs Allotment Profit \n {}',
        'Taken Containers: Spot vs Allotment \n {}',
        'Booked Containers: Spot vs Allotment \n {}',
        'Empty Containers \n {}',
        'Spot Market: Booked vs Taken \n {}',
        'Allotment Market: Booked vs Taken \n {}'
    ]

    file_names = [ 
            item.format(dataset_name) for item in save_templates 
    ]

    plot_titles = [
            item.format(make_dataset_title(dataset_name)) for item in title_templates
    ]

    scales = ['log', 'log', None, None, None, None, None ]

    for storages, types, png, scale, title in zip(
            storage_feed, type_feed, file_names, scales, plot_titles):
        algo_list = []
        amount_list = []
        type_list = []
        for algo in algorithms:
            for stats, name in zip(storages, types):
                algo_list.append(algo)
                type_list.append(name)
                amount_list.append(stats[algo])
        df = pd.DataFrame.from_dict({
            'Algo' : algo_list,
            'Amount' : amount_list,
            'Type' : type_list})
        if len(types) > 1:
            ax = sns.barplot(x='Algo', y='Amount', hue='Type', data=df)
        else:
            ax = sns.barplot(x='Algo', y='Amount', data=df)
        if scale is not None:
            ax.set_yscale(scale)
        plt.title(title)
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, png))
        plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    args = parse_arguments()
    main(args)

