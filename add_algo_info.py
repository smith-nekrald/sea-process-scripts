#!/usr/bin/env python3
""" Exports information from logdir into storage. Parses short_ouput_file.txt,
long_output_file.txt and evaluation.log. Executable script.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import TextIO
from typing import Dict
from typing import Any
from typing import Optional
from typing import List
from typing import Union

import os
import argparse
import json

from collections import OrderedDict

import datetime
import dateutil
import dateutil.parser

import numpy as np


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Adds launch information to storage."
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-d", "--dataset", type=str, required=True,
                        help="Path to the dataset folder inside logdir.")
    parser.add_argument("-s", "--storage", type=str,
                        required=True, help="Path to storage.")
    parser.add_argument("-f", "--force", action="store_true",
                        help="Erase previous results if found.")
    parser.add_argument("--suffix", type=str, default="",
                        help="Suffix to LR and Benders launches depending on method.")
    args: argparse.Namespace = parser.parse_args()
    return args


def process_long(args: argparse.Namespace) -> None:
    """ Parses long_ouput_file.txt and updates performance.json in storage.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    LONG_OUTPUT_FILE: str = "long_output_file.txt"
    ALGO_PERFORMANCE_FILE: str = "performance.json"

    storage_path: str = os.path.abspath(args.storage)
    dataset_path: str = os.path.abspath(args.dataset)

    dataset_name: str = os.path.basename(dataset_path)

    storage_set_path: str = os.path.join(storage_path, dataset_name)
    if not os.path.exists(storage_set_path):
        os.makedirs(storage_set_path)
    assert os.path.isdir(storage_set_path)

    path_to_file: str = os.path.join(dataset_path, LONG_OUTPUT_FILE)
    assert os.path.exists(path_to_file)
    assert os.path.isfile(path_to_file)

    path_to_out: str = os.path.join(storage_set_path, ALGO_PERFORMANCE_FILE)

    summary: Dict[str, Any] = OrderedDict()
    if os.path.exists(path_to_out):
        assert os.path.isfile(path_to_out)
        f_out: TextIO
        with open(path_to_out, "r") as f_out:
            summary = json.load(f_out, object_pairs_hook=OrderedDict)

    current_algo: Optional[str] = None
    algo_dict: Dict[str, Any] = OrderedDict()
    launch_dict: Dict[str, Any] = OrderedDict()
    suffix: str = args.suffix
    f_long: TextIO
    with open(path_to_file, "r") as f_long:
        line: str
        for line in f_long:
            tokens: List[str] = line.strip().split()
            if line.startswith("Algorithm:"):
                current_algo = tokens[1]
                algo_dict = OrderedDict()
                item: str
                for item in ["benders_allotment", "lr_spot"]:
                    if item in current_algo and len(suffix) > 0:
                        current_algo = current_algo.replace(item, item + "_" + suffix)
                if args.force or current_algo not in summary:
                    summary[current_algo] = algo_dict

            elif line.startswith("Launch:"):
                idx_launch: Union[int, str] = tokens[1]
                launch_dict: Dict[str, Any] = OrderedDict()
                algo_dict[idx_launch] = launch_dict

            elif line.startswith("revenue_estimation"):
                estimated_sum: str = tokens[2]
                estimated_spot: str = tokens[4]
                estimated_long: str = tokens[7][:-1]
                launch_dict["estimated_sum"] = estimated_sum
                launch_dict["estimated_spot"] = estimated_spot
                launch_dict["estimated_long"] = estimated_long

            elif line.startswith("full_profit"):
                full_profit: str = tokens[2]
                spot_profit: str = tokens[5]
                allot_profit: str = tokens[8]
                cont_profit: str = tokens[14]
                empty_cont_profit: str = tokens[20]
                empty_cont_sum: str = tokens[23]
                spot_market_cont: str = tokens[26]
                allotment_market_cont: str = tokens[29]
                bookings_spot: str = tokens[32]
                bookings_allotment: str = tokens[35]
                launch_dict["full_profit"] = full_profit
                launch_dict["spot_profit"] = spot_profit
                launch_dict["allotment_profit"] = allot_profit
                launch_dict["allotment_to_spot_revenue_ratio"] = (
                        float(allot_profit) / float(spot_profit))
                launch_dict["container_profit"] = cont_profit
                launch_dict["empty_container_profit"] = empty_cont_profit
                launch_dict["empty_container_sum"] = empty_cont_sum
                launch_dict["spot_market_containers"] = spot_market_cont
                launch_dict["allotment_market_containers"] = allotment_market_cont
                launch_dict["bookings_spot"] = bookings_spot
                launch_dict["bookings_allotment"] = bookings_allotment

            elif line.startswith("meanProfit"):
                mean_profit: str = tokens[2]
                std_profit: str = tokens[5]
                algo_dict["mean_profit"] = mean_profit
                algo_dict["std_profit"] = std_profit

            elif line.startswith("meanPercentage"):
                mean_percentage: str = tokens[2]
                std_percentage: str = tokens[5]
                algo_dict["mean_percentage"] = mean_percentage
                algo_dict["std_percentage"]  = std_percentage

    f_out: TextIO
    with open(path_to_out, "w") as f_out:
        json.dump(summary, f_out, indent=4)


def process_short(args: argparse.Namespace) -> None:
    """ Reads short_output_file.txt and updates compare.json in storage.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    SHORT_OUTPUT_FILE: str = "short_output_file.txt"
    ALGO_COMPARE_FILE: str = "compare.json"

    storage_path: str = os.path.abspath(args.storage)
    dataset_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(dataset_path)

    storage_set_path: str = os.path.join(storage_path, dataset_name)
    if not os.path.exists(storage_set_path):
        os.makedirs(storage_set_path)
    assert os.path.isdir(storage_set_path)

    path_to_file: str = os.path.join(dataset_path, SHORT_OUTPUT_FILE)
    assert os.path.exists(path_to_file)
    assert os.path.isfile(path_to_file)

    path_to_out: str = os.path.join(storage_set_path, ALGO_COMPARE_FILE)

    summary: List[Dict[str, Any]] = list()
    if os.path.exists(path_to_out):
        assert os.path.isfile(path_to_out)
        f_out: TextIO
        with open(path_to_out, "r") as f_out:
            summary = json.load(f_out, object_pairs_hook=OrderedDict)
    suffix: str = args.suffix

    fight_item: Optional[Dict[str, Any]] = None
    f_short: TextIO
    with open(path_to_file, "r") as f_short:
        line: str
        for line in f_short:
            tokens: List[str] = line.strip().split()
            if len(tokens) == 3 and tokens[1] == "vs":
                lhs: str = tokens[0]
                rhs: str = tokens[2]
                item: str
                for item in ["benders_allotment", "lr_spot"]:
                    if item in lhs and len(suffix) > 0:
                        lhs = lhs.replace(item, item + "_" + suffix)
                    if item in rhs and len(suffix) > 0:
                        rhs = rhs.replace(item, item + "_" + suffix)
                fight_item = OrderedDict()

                count: int = 0
                fight: Dict[str, Any]
                for fight in summary:
                    if fight["lhs"] == lhs and fight["rhs"] == rhs:
                        fight_item = fight
                        count += 1
                    if fight["rhs"] == lhs and fight["lhs"] == rhs:
                        fight_item = fight
                        count += 1
                    assert count < 2

                if count == 0:
                    summary.append(fight_item)
                elif not args.force:
                    fight_item = OrderedDict()

                fight_item["lhs"] = lhs
                fight_item["rhs"] = rhs

            elif line.startswith("CONFIDENCE"):
                fight_item["confidence"] = tokens[-1]
                fight_item["winner"] = tokens[1]
                fight_item["looser"] = tokens[3]

            elif line.startswith("MAX_ABSOLUTE_RELATIVE"):
                fight_item["parity"] = tokens[3]

    f_out: TextIO
    with open(path_to_out, "w") as f_out:
        json.dump(summary, f_out, indent=4)


def time_from_line(line: str) -> datetime.datetime:
    """ Converts string to datetime.

    Args:
        line: String with date-time.

    Returns:
        Datetime object, converted from line.
    """
    return dateutil.parser.parse(line)


def process_time(args: argparse.Namespace) -> None:
    """ Reads evaluation.log and updates time.json in storage.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    LOG_FILE: str; TARGET_JSON: str
    LOG_FILE, TARGET_JSON = "evaluation.log", "time.json"

    storage_path: str = os.path.abspath(args.storage)
    dataset_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(dataset_path)

    storage_set_path: str = os.path.join(storage_path, dataset_name)
    if not os.path.exists(storage_set_path):
        os.makedirs(storage_set_path)
    assert os.path.isdir(storage_set_path)

    path_to_file: str = os.path.join(dataset_path, LOG_FILE)
    if not os.path.exists(path_to_file):
        path_to_file = os.path.join(dataset_path, "split/0", LOG_FILE)

    assert os.path.exists(path_to_file) and os.path.isfile(path_to_file)

    path_to_out: str = os.path.join(storage_set_path, TARGET_JSON)

    summary: Dict[str, Any] = OrderedDict()
    key: str
    for key in ["mean_time", "times"]:
        if key not in summary:
            summary[key] = OrderedDict()

    if os.path.exists(path_to_out):
        assert os.path.isfile(path_to_out)
        f_out: TextIO
        with open(path_to_out, "r") as f_out:
            summary = json.load(f_out, object_pairs_hook=OrderedDict)
    suffix: str = args.suffix

    algo_now: Optional[str]
    time_start: Optional[datetime.datetime]; time_end: Optional[datetime.datetime]
    algo_now, time_start, time_end = None, None, None

    algo2times: Dict[str, Any] = OrderedDict()
    f_log: TextIO
    with open(path_to_file, "r") as f_log:
        line: str
        for line in f_log:
            tokens: List[str] = line.strip().split()
            if "Started evaluation for algorithm:" in line:
                start_line: str = tokens[0] + " " + tokens[1]
                algo_now: str = tokens[-1]
                time_start: datetime.datetime = time_from_line(start_line)
                item: str
                for item in ["benders_allotment", "lr_spot"]:
                    if item in algo_now and len(suffix) > 0:
                        algo_now = algo_now.replace(item, item + "_" + suffix)

            elif "fullProfit" in line:
                end_line: str = tokens[0] + " " + tokens[1]
                time_end: datetime.datetime = time_from_line(end_line)

                if algo_now not in algo2times:
                    algo2times[algo_now] = list()
                algo2times[algo_now].append(
                        (time_end - time_start) / datetime.timedelta(minutes=1))

    key: str; array: List[Any]
    for key, array in algo2times.items():
        mean_minutes: float = float(np.mean(array))
        if len(array) > 1:
            mean_minutes = float(np.mean(array[1:]))

        mean_summary: Dict[str, Any] = summary["mean_time"]
        time_summary: Dict[str, Any] = summary["times"]
        if key in mean_summary and not args.force:
            continue
        mean_summary[key] = mean_minutes
        time_summary[key] = array

    f_out: TextIO
    with open(path_to_out, "w") as f_out:
        json.dump(summary, f_out, indent=4)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point.

    Args:
        args: Namespace with parsed arguments.
    """
    assert os.path.isdir(args.dataset)
    if not os.path.exists(args.storage):
        os.makedirs(args.storage)
    assert os.path.isdir(args.storage)
    process_long(args)
    process_short(args)
    process_time(args)


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    main(args)
