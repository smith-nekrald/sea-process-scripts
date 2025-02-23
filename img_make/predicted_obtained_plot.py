#!/usr/bin/env python3
""" Executable script for creating predicted-vs-obtained comparison plot."""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import List
from typing import Dict
from typing import Any
from typing import Tuple
from typing import Optional

import os
import sys
import pathlib
import argparse
import logging

import numpy as np
import pandas as pd

import seaborn as sns
import matplotlib.pyplot as plt

from collections import OrderedDict

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))
    sys.path.append(str(_file_path.absolute().parent.parent.parent))

from process.img_make.img_utils import rename_algo
from process.img_make.img_utils import read_summary
from process.img_make.img_utils import config_seaborn
from process.img_make.img_utils import general_argument_parse
from process.img_make.img_utils import make_dataset_title


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Creates predicted-vs-obtained comparison plot."
    return general_argument_parse(description)


def expand_future(update_times: List[float], future_value: List[float],
                  event_real_times: List[float]) -> Tuple[List[float], List[float]]:
    """ Modifies update_times and future_values according to
    information mentioned in event_real_times.

    Args:
        update_times: Times of updates.
        future_value: Values estimated at updates.
        event_real_times: The list with event real times.

    Returns:
        Tuple with two elements. The first is modified update_times,
        the second is modified future_value.
    """
    full_future: List[float]; full_times: List[float]
    full_future, full_times = list(), list()
    idx: int = 0
    next_time: float = -1e100
    this_value: float = future_value[0]

    real_time: float
    for real_time in event_real_times:
        while real_time >= next_time:
            if idx + 1 < len(update_times):
                this_value = future_value[idx]
                next_time = update_times[idx + 1]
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


def filter_future(future_times: Optional[List[float]], future_values: Optional[List[float]]
                  ) -> Tuple[Optional[List[float]], Optional[List[float]]]:
    """ Filter future values s.t. there are no infeasible times.

    Args:
        future_times: The list with estimation times.
        future_values: The list with estimated values.

    Returns:
        Tuple with fixed <future_times, future_values>.
    """
    if future_times is None or future_values is None:
        return None, None
    res_times: List[float]
    res_values: List[float]
    res_times, res_values = list(), list()
    time: float; value: float
    for time, value in zip(future_times, future_values):
        MAX_FEASIBLE_VALUE: float = 1e30
        if value < MAX_FEASIBLE_VALUE:
            res_times.append(time)
            res_values.append(value)
    if len(res_times) == 0 or len(res_values) == 0:
        return None, None
    return res_times, res_values


def main(args: argparse.Namespace) -> None:
    """ Creates predicted-vs-obtained comparison plot.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    TRG_JSON: str = 'eval_stats.json'
    summary: Dict[str, Any]; dataset_name: str; export_path: str
    summary, dataset_name, export_path = read_summary(args, TRG_JSON)

    if summary is None:
        logging.error("Summary not found!")
        return

    # Putting information to a Data Structure. Structure of each dict: algo -> (vals, times).
    algo2future: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2past: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2sum: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2spot_profit_now: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2long_profit_now: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2spot_book_now: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2spot_shipped_now: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2long_shipped_now: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()
    algo2empty_now: Dict[str, Tuple[List[float], List[float]]] = OrderedDict()

    algo_name: str; data: Dict[str, Any]
    for algo_name, data in summary.items():
        algo: str = rename_algo(algo_name)
        algo_story: Dict[str, Any] = data["algo_story"]
        eval_story: Dict[str, Any] = data["eval_story"]

        real_times: List[float] = eval_story["event_real_time"]

        profit_now: List[float] = eval_story["profit_now"]
        algo2past[algo] = (profit_now, real_times)

        spot_profit_now: List[float] = eval_story["spot_profit_now"]
        algo2spot_profit_now[algo] = (spot_profit_now, real_times)
        long_profit_now: List[float] = eval_story["allotment_profit_now"]
        algo2long_profit_now[algo] = (long_profit_now, real_times)

        spot_bookings_now: List[float] = eval_story["spot_bookings_count_now"]
        algo2spot_book_now[algo] = (spot_bookings_now, real_times)

        spot_shipped_now: List[float] = eval_story["spot_container_count_now"]
        algo2spot_shipped_now[algo] = (spot_shipped_now, real_times)
        long_shipped_now: List[float] = eval_story["long_container_count_now"]
        algo2long_shipped_now[algo] = (long_shipped_now, real_times)

        empty_count_now: List[float] = eval_story["empty_containers_count_now"]
        algo2empty_now[algo] = (empty_count_now, real_times)

        update_real_times: Optional[List[float]] = None
        future_value: Optional[List[float]] = None
        if "event_time" in algo_story:
            update_real_times: List[float] = algo_story["event_time"]
        if "future_value" in algo_story:
            future_value: List[float] = algo_story["future_value"]
        elif "ipopt_future_value" in algo_story:
            future_value: List[float] = algo_story["ipopt_future_value"]

        update_real_times, future_value = filter_future(update_real_times, future_value)

        if update_real_times is not None and future_value is not None:
            update_real_times, future_value = expand_future(
                        update_real_times, future_value, real_times)

        if update_real_times is not None:
            assert len(update_real_times) == len(real_times)
            idx: int
            for idx in range(len(real_times)):
                assert real_times[idx] == update_real_times[idx]
            algo2future[algo] = (future_value, real_times)
            arr_sum: np.array = np.array(future_value) + np.array(profit_now)
            algo2sum[algo] = (arr_sum.tolist(), real_times)

    # Now logic corresponding to actual plots.

    # Part 1: Comparing all algorithms by a fixed parameter.
    params_fixed: List[Dict[str, Tuple[List[float], List[float]]]] = [
        algo2past, algo2sum, algo2future, algo2spot_profit_now, algo2long_profit_now,
        algo2spot_book_now, algo2spot_shipped_now, algo2long_shipped_now, algo2empty_now]
    titles: List[str] = [
        "Profit by Time", "Profit+Estimation by Time", "Estimation by Time",
        "Spot Profit by Time", "Allotment Profit by Time", "Spot Bookings by Time",
        "Spot Shipped by Time", "Long Shipped by Time", "Empty Count by Time"]
    templates: List[str] = [
        "profit_{}.eps", "sum_{}.eps", "future_{}.eps", "spot_profit_{}.eps",
        "allotment_profit_{}.eps", "spot_bookings_{}.eps", "spot_shipped_{}.eps",
        "allotment_shipped_{}.eps", "empty_{}.eps"]
    plot_algo_comparison(params_fixed, titles, templates, export_path, dataset_name)

    # Part 2: For each algorithm, drawing different curves on same plot.
    # 1: Past, Sum, Future
    # 2: Spot Profit, Long Profit
    # 3: Spot Shipped, Long Shipped, Empty Shipped
    algo_names: List[str] = list(algo2past.keys())
    algo: str
    for algo in algo_names:
        tuned_name: str = algo.replace("\n","_").replace(" ", "_")
        templates: List[str] = ["past_sum_future_{}_{}.eps",
                                "spot_long_profit_{}_{}.eps",
                                "spot_long_empty_shipped_{}_{}.eps"]
        files: List[str] = [item.format(dataset_name, tuned_name) for item in templates]
        params: List[List[List[float]]] = [
            [algo2past[algo][0]],
            [algo2spot_profit_now[algo][0], algo2long_profit_now[algo][0]],
            [algo2spot_shipped_now[algo][0], algo2long_shipped_now[algo][0],
                algo2empty_now[algo][0]]
        ]
        index: Any = algo2past[algo][1]
        columns: List[List[str]] = [["Past Value"], ["Spot Profit", "Long Profit"],
                                    ["Spot Shipped",  "Long Shipped", "Empty Shipped"]]
        title_templates: List[str] = [
            "Past, Sum, Future Values \n {} \n {}", "Spot and Long Profit \n {} \n {}",
            "Spot-Long-Empty Shipped \n {} \n {}"]
        titles: List[str] = [
            item.format(make_dataset_title(dataset_name), tuned_name) for item in title_templates]
        algo: str
        if algo in algo2future:
            params[0].append(algo2future[algo][0])
            columns[0].append("Future Value")
        if algo in algo2sum:
            params[0].append(algo2sum[algo][0])
            columns[0].append("Sum")
        plot_algo_properties(params, index, columns, titles, files, export_path)


def plot_algo_properties(params: List[List[List[float]]], index: Any,
                         columns: List[List[str]], titles: List[str],
                         files: List[str], export_path: str) -> None:
    """ Plots algorithm properties. Generic method. Creates several plots,
    one for each particular entry in zip(params, columns, titles, files).

    Args:
        params: List with parameters to plot.
        index:  List with common index (per each plot).
        columns: List with frame column names.
        titles: List with plot titles.
        files: List with file names to save each plot.
        export_path: Path to the common save place, s.t. the saving place is
            os.path.join(export_path, files[idx]).
    """
    data: List[List[float]]; cols: List[str]; title: str; eps: str
    for data, cols, title, eps in zip(params, columns, titles, files):
        wide_df: pd.DataFrame = pd.DataFrame(np.array(data).T, index, cols)
        ax: Any = sns.lineplot(data=wide_df, dashes=False)
        ax.set_xlabel("Time from start (in days)")
        ax.set_ylabel("Amount")
        plt.title(title)
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, eps))
        plt.clf()


def plot_algo_comparison(params: List[Dict[str, Any]], titles: List[str],
                         templates: List[str], export_path: str, dataset_name: str) -> None:
    """ Generic method to plot algorithm comparisons. Makes several plots, one for each entry
    in zip(params, titles, templates).

    Args:
        params: List with plot parameters.
        titles: List with plot titles.
        templates: List with filename templates.
        export_path: The folder for saving the images.
        dataset_name: The name of the dataset. Helps to create the name of export file.
    """
    algo2stats: Dict[str, Any]; name: str; eps: str
    for algo2stats, name, eps in zip(params, titles, templates):
        values: List[float] = list()
        index: Any = None
        names: List[str] = list()
        algo: str; info: Any
        for algo, info in algo2stats.items():
            values.append(info[0])
            names.append(algo)
            index = info[1]
        if index is None:
            return
        wide_df: pd.DataFrame = pd.DataFrame(np.array(values).T, index, names)
        ax: Any = sns.lineplot(data=wide_df, dashes=False)
        plt.title(name + "\n{}".format(make_dataset_title(dataset_name)))
        ax.set_xlabel("Time from start (in days)")
        ax.set_ylabel("Amount")
        plt.gcf().set_size_inches(14.7, 9.27)
        plt.savefig(os.path.join(export_path, eps.format(dataset_name)))
        plt.clf()


if __name__ == '__main__':
    config_seaborn(sns)
    logging.basicConfig(level=logging.DEBUG)
    args: argparse.Namespace = parse_arguments()
    main(args)
