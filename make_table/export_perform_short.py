#!/usr/bin/env python3
""" Exports performance information from storage into short summary. Either to LaTeX or Word. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import Any
from typing import Union
from typing import List
from typing import TextIO

import os
import json
import argparse
import pathlib
import sys

from collections import OrderedDict

import pandas as pd
import numpy as np

import docx

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))
    sys.path.append(str(_file_path.absolute().parent.parent.parent))

from process.make_table.utils import pandas2docx
from process.make_table.utils import make_dataset_title
from process.make_table.utils import rename_algo


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed arguments.
    """
    description: str = "Exports perform short storage. \n"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str, required=True,
                        help="Path to storage.")
    parser.add_argument("-x", "--export", type=str, required=True,
                        help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
                        help="Add documentclass and etc.")
    parser.add_argument("--only", type=str, default=None,
                        help="The only dataset to process.")
    parser.add_argument("--format", choices=['tex', 'docx'],
                        required=True, help="Output Format.")
    args: argparse.Namespace = parser.parse_args()
    return args


def expand_summary(launch: Dict[Union[int, str], Any], result_count: Dict[str, List[Any]],
                   result_profit: Dict[str, List[Any]], algo_name: str) -> None:
    """ Reads launch information from storage and updates result-count and result-profit
    accordingly.

    Args:
        launch: The launch information, in the format read from json.
        result_count: Dictionary for counts, in pandas-convertible format.
            This dictionary is updated with information from launch.
        result_profit: Dictionary for profits, in pandas-convertible format.
            This dictionary is updated with information from launch.
        algo_name: The name of the algorithm.
    """
    algo_name: str = rename_algo(algo_name)
    ALGO_NAME: str = "algo_name"
    result: Dict[str, List[Any]]
    for result in [result_count, result_profit]:
        if ALGO_NAME not in result:
            result[ALGO_NAME] = list()
        result[ALGO_NAME].append(algo_name)

    accumulator: Dict[str, List[float]] = OrderedDict()
    id_launch: Union[int, str]; obj: Dict[str, Any]
    for id_launch, obj in launch.items():
        if type(obj) is str:
            continue
        key: str; value: Union[str, float]
        for key, value in obj.items():
            if "estimated" in key:
                continue
            key = key.replace("empty_container", "empty")
            key = key.replace("spot_market", "spot")
            key = key.replace("allotment_market", "allotment")
            value = float(value)
            if key not in accumulator:
                accumulator[key] = list()
            accumulator[key].append(value)

    key: str; array: List[float]
    for key, array in accumulator.items():
        if "estimated" in key:
            continue
        average: float = float(np.mean(np.array(array)))
        result = result_profit
        if "profit" not in key:
            result = result_count
        if key not in result:
            result[key] = list()
        result[key].append(average)


def process_tex(args: argparse.Namespace) -> None:
    """ Export performance summary to LaTeX. Short format.

    Args:
        args: Namespace with CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)

    PEFRORMANCE_JSON: str = "performance.json"
    out_file: TextIO = open(export_path, "w")

    if args.add_title:
        out_file.write("\\documentclass[9pt]{extarticle}\n")
        out_file.write("\\usepackage{booktabs,siunitx}\n")
        out_file.write(
            "\\usepackage[a4paper, left=3mm, top=3mm, bottom=3mm, right=3mm]{geometry}\n\n")
        out_file.write("\\begin{document}\n\n")
        out_file.write("\\scriptsize \n\n")

    dataset_name: str
    for dataset_name in os.listdir(storage_path):
        if args.only is not None and dataset_name.strip() != args.only.strip():
            continue
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            perform_json_path: str = os.path.join(set_dir_path, PEFRORMANCE_JSON)
            json_path: str
            for json_path in [perform_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            perform_obj: Dict[str, Any] = json.load(
                open(perform_json_path), object_pairs_hook=OrderedDict)
            result_cnt: Dict[str, List[Any]]
            result_prf: Dict[str, List[Any]]
            result_cnt, result_prf = OrderedDict(), OrderedDict()

            key: str; launch: Dict[str, Any]
            for key, launch in perform_obj.items():
                key = rename_algo(key)
                expand_summary(launch, result_cnt, result_prf, key)

            pd_summary_cnt: pd.DataFrame = pd.DataFrame.from_dict(result_cnt)
            tex_summary_cnt: str = pd_summary_cnt.to_latex(
                    float_format='% 4.2f', escape=True, index=False)
            pd_summary_prf: pd.DataFrame = pd.DataFrame.from_dict(result_prf)
            tex_summary_prf: str = pd_summary_prf.to_latex(
                    float_format='% 4.2f', escape=True, index=False)

            if args.add_title:
                section_title: str = make_dataset_title(dataset_name)
                out_file.write("\\normalsize\n\n")
                out_file.write(f"\section{" + section_title + "}\n\n")

            out_file.write("\\scriptsize \n\n")
            out_file.write(tex_summary_cnt)
            out_file.write("\n\n")
            out_file.write(tex_summary_prf)
            out_file.write("\n\n")

    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


def process_docx(args: argparse.Namespace) -> None:
    """ Export performance summary to Microsoft Word. Short format.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    PEFRORMANCE_JSON: str = "performance.json"
    doc: docx.Document = docx.Document()

    dataset_name: str
    for dataset_name in os.listdir(storage_path):
        if args.only is not None and dataset_name.strip() != args.only.strip():
            continue
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            perform_json_path: str = os.path.join(set_dir_path, PEFRORMANCE_JSON)
            json_path: str
            for json_path in [perform_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            perform_obj: Dict[str, Any] = json.load(
                open(perform_json_path), object_pairs_hook=OrderedDict)

            result_cnt: Dict[str, List[Any]]; result_prf: Dict[str, List[Any]]
            result_cnt, result_prf = OrderedDict(), OrderedDict()

            key: str; launch: Dict[str, Any]
            for key, launch in perform_obj.items():
                key = key.replace("<", "").replace(">", "").replace(
                        "StrategicAlgorithm", "").replace("Algorithm", "").replace(":", "")
                expand_summary(launch, result_cnt, result_prf, key)

            pd_summary_cnt: pd.DataFrame = pd.DataFrame.from_dict(result_cnt)
            pd_summary_prf: pd.DataFrame = pd.DataFrame.from_dict(result_prf)
            pandas2docx(pd_summary_cnt, doc, heading=make_dataset_title(dataset_name), lvl=2)
            pandas2docx(pd_summary_prf, doc)

    doc.save(export_path)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Decides on the format and calls corresponding functions.

    Args:
        args: Namespace with parsed arguments.
    """
    if args.format == 'tex':
        process_tex(args)
    elif args.format == 'docx':
        process_docx(args)
    else:
        raise ValueError("Unknown format.")


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    main(args)

