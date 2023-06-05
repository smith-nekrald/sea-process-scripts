#!/usr/bin/env python3
"""Executable script to add evaluation information and gradient method information to storage."""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Dict
from typing import TextIO
from typing import Any
from typing import Optional
from typing import List
from typing import Union

import os
import argparse
import json

from collections import OrderedDict


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Adds launch information."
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


def process_gm(args: argparse.Namespace) -> None:
    """ Parses gradient methods logs and updates gm_stats.json with obtained information.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    JSON_FILE: str = "gm_stats.json"

    storage_path: str = os.path.abspath(args.storage)
    dataset_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(dataset_path)

    storage_set_path: str = os.path.join(storage_path, dataset_name)
    if not os.path.exists(storage_set_path):
        os.makedirs(storage_set_path)
    assert os.path.isdir(storage_set_path)

    path_to_logs: str = os.path.join(dataset_path, "split/0/gm")
    if not os.path.exists(path_to_logs):
        return
    assert os.path.exists(path_to_logs)
    assert os.path.isdir(path_to_logs)

    path_to_file: Optional[str] = None
    have_files: bool = False
    item: str
    for item in os.listdir(path_to_logs):
        if "_0_" in item and not ".swp" in item:
            have_files = True
            path_to_file: str = os.path.join(path_to_logs, item)

    if not have_files:
        return

    path_to_out: str = os.path.join(storage_set_path, JSON_FILE)

    summary: Dict[str, Any] = OrderedDict()
    if os.path.exists(path_to_out):
        assert os.path.isfile(path_to_out)
        f_out: TextIO
        with open(path_to_out, "r") as f_out:
            summary = json.load(f_out, object_pairs_hook=OrderedDict)

    f_log: TextIO
    with open(path_to_file, "r") as f_log:
        algo_id: str
        key: Optional[str]; array: Optional[List[float]]
        key, array = None, None
        target_summary: Optional[Dict[str, Any]] = None
        line: str
        for line in f_log:
            tokens: List[str] = line.strip().split()
            if "Algo ID:" in line:
                algo_id = tokens[-1]
                target_summary = OrderedDict()
                if algo_id not in summary:
                    summary[algo_id] = target_summary
                if args.force:
                    target_summary = summary[algo_id]
                continue
            if "Call Time:" in line:
                assert tokens[-1] == str(0)
                continue
            if ":" in line:
                key = tokens[0]
            else:
                array = [float(item) for item in tokens]
                target_summary[key] = array

    f_out: TextIO
    with open(path_to_out, "w") as f_out:
        json.dump(summary, f_out, indent=4)


def list2nums(array: List[Any]) -> List[Union[float, int]]:
    """ Converts array with strings, integers or floats into  a list of integers or floats.

    Args:
        array: Initial array to convert.

    Returns:
        The converted array.
    """
    result: List[Union[float, int]] = list()
    for item in array:
        number: Union[float, int]
        try:
            number = int(item)
        except:
            number = float(item)
        result.append(number)
    return result


def process_eval(args: argparse.Namespace) -> None:
    """ Parses evaluation story and saves to eval_stats.json in storage.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    JSON_FILE: str = "eval_stats.json"

    storage_path: str = os.path.abspath(args.storage)
    dataset_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(dataset_path)

    storage_set_path: str = os.path.join(storage_path, dataset_name)
    if not os.path.exists(storage_set_path):
        os.makedirs(storage_set_path)
    assert os.path.isdir(storage_set_path)

    path_to_logs: str = os.path.join(dataset_path, "split/0/eval_story")
    if not os.path.exists(path_to_logs):
        return

    assert os.path.exists(path_to_logs)
    assert os.path.isdir(path_to_logs)

    have_files: bool = False
    item: str
    for item in os.listdir(path_to_logs):
        have_files = True
    if not have_files:
        return

    path_to_out: str = os.path.join(storage_set_path, JSON_FILE)

    summary: Dict[str, Any] = OrderedDict()
    if os.path.exists(path_to_out):
        assert os.path.isfile(path_to_out)
        f_out: TextIO
        with open(path_to_out, "r") as f_out:
            summary: Dict[str, Any] = json.load(f_out, object_pairs_hook=OrderedDict)

    suffix: str = args.suffix
    item_name: str
    for item_name in os.listdir(path_to_logs):
        if item_name.startswith("story") and item_name.endswith(".out"):
            path_to_item: str = os.path.join(path_to_logs, item_name)
            algo_now: Optional[str] = None
            algo_story: Dict[str, List[Any]] = OrderedDict()
            eval_story: Dict[str, List[Any]] = OrderedDict()

            f_item: TextIO
            with open(path_to_item, "r") as f_item:
                story: Optional[Dict[str, List[Any]]] = None
                market_count: int = 0
                key: Optional[str]; array: Optional[List[Any]]
                key, array = None, None
                line: str
                for line in f_item:
                    tokens: List[str] = line.strip().split()
                    if "Market:" == tokens[0]:
                        market_count += 1
                        if market_count > 1:
                            break
                        continue
                    elif "Algo:" == tokens[0]:
                        algo_now = tokens[1]
                        for item in ["benders_allotment", "lr_spot"]:
                            if item in algo_now and len(suffix) > 0:
                                algo_now = algo_now.replace(item, item + "_" + suffix)
                        continue
                    elif "AlgoStory:" == tokens[0]:
                        story = algo_story
                        continue
                    elif "EvalStory:" == tokens[0]:
                        story = eval_story
                        continue

                    if ":" in line and ":" == tokens[1]:
                        key = tokens[0]
                    else:
                        array = list2nums(tokens)
                        story[key] = array

            if "allotment_value" in algo_story and "start_real_time" in algo_story:
                start_real: float = algo_story["start_real_time"][0]
                allotment_value: float = algo_story["allotment_value"][0]
                if "event_time" not in algo_story:
                    algo_story["event_time"] = [start_real]
                    algo_story["future_value"] = [allotment_value]
                future_value_array: Optional[List[float]] = None
                event_time_array: List[float] = algo_story["event_time"]
                if "future_value" in algo_story:
                    future_value_array = algo_story["future_value"]
                elif "ipopt_future_value" in algo_story:
                    future_value_array = algo_story["ipopt_future_value"]

                if event_time_array[0] != start_real:
                    event_time_array.insert(0, start_real)
                    future_value_array.insert(0, allotment_value)

            all_story: Dict[str, Any] = OrderedDict()
            all_story["algo_story"] = algo_story
            all_story["eval_story"] = eval_story

            if algo_now not in summary or args.force:
                summary[algo_now] = all_story

    f_out: TextIO
    with open(path_to_out, "w") as f_out:
        json.dump(summary, f_out, indent=4)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    assert os.path.isdir(args.dataset)
    if not os.path.exists(args.storage):
        os.makedirs(args.storage)
    assert os.path.isdir(args.storage)
    process_gm(args)
    process_eval(args)


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    main(args)
