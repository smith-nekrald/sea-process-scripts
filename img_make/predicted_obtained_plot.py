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
    description = "Creates predicted vs obtained plot."
    return general_argument_parse(description)


def expand_future(update_times, future_value, event_real_times):
    full_future, full_times = [], []

    idx = 0
    next_time = -1e100
    this_value = future_value[0]

    for real_time in event_real_times:
        while real_time >= next_time:
            if idx + 1 < len(update_times):
                this_value = future_value[idx]
                next_time  = update_times[idx + 1]
                idx += 1
            elif idx + 1 == len(update_times):
                this_value = future_value[idx]
                next_time = 1e100
                idx += 1
            else:
                break
        if real_time < next_time:
            full_times.append(real_time)
            full_future.append(this_value)

    return full_times, full_future


def filter_future(future_times, future_values):
    if future_times is None or future_values is None:
        return None, None
    res_times, res_values = [], []
    for time, value in zip(future_times, future_values):
        if value < 1e30:
            res_times.append(time)
            res_values.append(value)
    if len(res_times) == 0 or len(res_values) == 0:
        return None, None
    return res_times, res_values


def main(args):
    TRG_JSON = 'eval_stats.json'
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)

    if summary is None:
        print("Summary not found!")
        return

    # Putting information to a Data Structure.
    algo2future = OrderedDict() # algo -> (vals, times)
    algo2past   = OrderedDict() # algo -> (vals, times)
    algo2sum    = OrderedDict() # algo -> (vals, times)

    algo2spot_profit_now = OrderedDict() # algo -> (vals, times)
    algo2long_profit_now = OrderedDict() # algo -> (vals, times)

    algo2spot_book_now   = OrderedDict() # algo -> (vals, times)

    algo2spot_taken_now  = OrderedDict() # algo -> (vals, times)
    algo2long_taken_now  = OrderedDict() # algo -> (vals, times)

    algo2empty_now = OrderedDict() # algo -> (vals, times)



    for algo_name, data in summary.items():
        algo = rename_algo(algo_name)
        algo_story = data["algo_story"]
        eval_story = data["eval_story"]

        real_times = eval_story["event_real_time"]

        profit_now = eval_story["profit_now"]
        algo2past[algo] = (profit_now, real_times)

        spot_profit_now = eval_story["spot_profit_now"]
        algo2spot_profit_now[algo] = (spot_profit_now, real_times)
        long_profit_now = eval_story["allotment_profit_now"]
        algo2long_profit_now[algo] = (long_profit_now, real_times)

        spot_bookings_now = eval_story["spot_bookings_count_now"]
        algo2spot_book_now[algo] = (spot_bookings_now, real_times)

        spot_taken_now = eval_story["spot_container_count_now"]
        algo2spot_taken_now[algo] = (spot_taken_now, real_times)
        long_taken_now = eval_story["long_container_count_now"]
        algo2long_taken_now[algo] = (long_taken_now, real_times)

        empty_count_now = eval_story["empty_containers_count_now"]
        algo2empty_now[algo] = (empty_count_now, real_times)

        update_real_times = None
        future_value = None
        if "event_time" in algo_story:
            update_real_times = algo_story["event_time"]
        if "future_value" in algo_story:
            future_value = algo_story["future_value"]
        elif "ipopt_future_value" in algo_story:
            future_value = algo_story["ipopt_future_value"]

        update_real_times, future_value = filter_future(update_real_times, future_value)

        if update_real_times is not None and future_value is not None:
            update_real_times, future_value = expand_future(
                        update_real_times, future_value, real_times)

        if update_real_times is not None:
            assert len(update_real_times) == len(real_times)
            for idx in range(len(real_times)):
                assert real_times[idx] == update_real_times[idx]
            algo2future[algo] = (future_value, real_times)
            arr_sum = np.array(future_value) + np.array(profit_now)
            algo2sum[algo] = (arr_sum.tolist(), real_times)

    # Now logic corresponding to actual plots.

    # Part 1: Comparing all algorithms by a fixed parameter.
    params = [algo2past,
            algo2sum, algo2future,
            algo2spot_profit_now, algo2long_profit_now,
            algo2spot_book_now, algo2spot_taken_now,
            algo2long_taken_now, algo2empty_now]

    titles = ["Profit by Time",
            "Profit+Estimation by Time", "Estimation by Time",
            "Spot Profit by Time", "Allotment Profit by Time",
            "Spot Bookings by Time", "Spot Taken by Time",
            "Long Taken by Time", "Empty Count by Time"]

    templates = ["profit_{}.png",
            "sum_{}.png", "future_{}.png",
            "spot_profit_{}.png", "allotment_profit_{}.png",
            "spot_bookings_{}.png", "spot_taken_{}.png",
            "allotment_taken_{}.png", "empty_{}.png"]

    plot_algo_comparison(
            params, titles, templates,
            export_path, dataset_name)

    # Part 2: For each algorithm, drawing different curves on same plot.
    # 1: Past, Sum, Future
    # 2: Spot Profit, Long Profit
    # 3: Spot Taken, Long Taken, Empty Taken

    algo_names = list(algo2past.keys())
    for algo in algo_names:
        tuned_name = algo.replace("\n","_").replace(" ", "_")
        templates = ["past_sum_future_{}_{}.png",
                "spot_long_profit_{}_{}.png",
                "spot_long_empty_taken_{}_{}.png"]
        files = [item.format(dataset_name, tuned_name) for item in templates]
        params = [
                [algo2past[algo][0]],
                [algo2spot_profit_now[algo][0], algo2long_profit_now[algo][0]],
                [algo2spot_taken_now[algo][0], algo2long_taken_now[algo][0], algo2empty_now[algo][0]]
        ]
        index = algo2past[algo][1]
        columns = [
                [ "Past Value" ],
                [ "Spot Profit", "Long Profit" ],
                [ "Spot Taken",  "Long Taken", "Empty Taken"]
        ]
        title_templates = [ "Past, Sum, Future Values \n {} \n {}",
            "Spot and Long Profit \n {} \n {}",
            "Spot-Long-Empty Taken \n {} \n {}" ]
        titles = [item.format(make_dataset_title(dataset_name), tuned_name) for item in title_templates]

        if algo in algo2future:
            params[0].append(algo2future[algo][0])
            columns[0].append("Future Value")
        if algo in algo2sum:
            params[0].append(algo2sum[algo][0])
            columns[0].append("Sum")
        plot_algo_properties(params, index, columns, titles, files, export_path)


def plot_algo_properties(params, index, columns, titles, files, export_path):
    for data, cols, title, png in zip(params, columns, titles, files):
        wide_df = pd.DataFrame(np.array(data).T, index, cols)
        ax = sns.lineplot(data=wide_df, dashes=False)
        ax.set_xlabel("Time from start (in days)")
        ax.set_ylabel("Amount")
        plt.title(title)
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, png))
        plt.clf()


def plot_algo_comparison(
        params, titles, templates, export_path, dataset_name):
    for algo2stats, name, png in zip(params, titles, templates):
        values = []
        index = None
        names = []
        for algo, info in algo2stats.items():
            values.append(info[0])
            names.append(algo)
            index = info[1]
        if index is None:
            return
        wide_df = pd.DataFrame(np.array(values).T, index, names)
        ax = sns.lineplot(data=wide_df, dashes=False)
        plt.title(name + "\n{}".format(make_dataset_title(dataset_name)))
        ax.set_xlabel("Time from start (in days)")
        ax.set_ylabel("Amount")
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, png.format(dataset_name)))
        plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    args = parse_arguments()
    main(args)

