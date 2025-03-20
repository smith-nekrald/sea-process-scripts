#!/usr/bin/env python3
""" Exports information from performance.json in storage into
long format, either to LaTeX or MS Word.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import List
from typing import Any
from typing import Tuple
from typing import Union
from typing import TextIO

import os
import json
import argparse
import pathlib
import sys

from collections import OrderedDict

import pandas as pd
import docx

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))
    sys.path.append(str(_file_path.absolute().parent.parent.parent))

from process.make_table.utils import pandas2docx
from process.make_table.utils import rename_algo
from process.make_table.utils import make_dataset_title


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Exports long performance from storage. \n"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str,
                        required=True, help="Path to storage")
    parser.add_argument("-x", "--export", type=str,
                        required=True, help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
                        help="Add documentclass and etc.")
    parser.add_argument("--only", type=str, default=None,
                        help="The only dataset to process.")
    parser.add_argument("--format", choices=['tex', 'docx'],
                        required=True, help="Output Format.")
    parser.add_argument("--limit", type=int, default=10,
                        help="Limit amount of sets to present.")
    args: argparse.Namespace = parser.parse_args()
    return args


def transform_launch_info(launch: Dict[str, Any], args: argparse.Namespace
                          ) -> Tuple[Dict[str, List[Any]], Dict[str, List[Any]]]:
    """ Converts launch info to a format, compatible with creating pandas DataFrame.

    Args:
        launch:  Launching information.
        args: Namespace with CLI arguments.

    Returns:
        Tuple with dictionaries in a format, compatible for creating pandas DataFrame.
    """
    profit_result: Dict[str, List[Any]] = OrderedDict()
    other_result: Dict[str, List[Any]] = OrderedDict()

    counter: int = 0
    id_launch: Union[str, int]; obj: Dict[str, Any]
    for id_launch, obj in launch.items():
        if type(obj) is str:
            continue
        counter += 1
        if counter > args.limit:
            break
        key: str; value: Union[str, int, float]
        for key, value in obj.items():
            key = key.replace("empty_container", "empty")
            key = key.replace("spot_market", "spot")
            key = key.replace("allotment_market", "allotment")
            result: Dict[str, List[Any]] = other_result
            if "profit" in key or "estimated" in key:
                result = profit_result
                value = float(value)
            else:
                value = int(value)
            if key not in result:
                result[key] = list()
            result[key].append(value)

    return profit_result, other_result


def process_tex(args: argparse.Namespace) -> None:
    """ Exports performance from storage to LaTeX. Long format.

    Args:
        args: Namespace with parsed CLI arguments.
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
        out_file.write("\\footnotesize \n\n")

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

            if args.add_title:
                section_title: str = make_dataset_title(dataset_name)
                out_file.write("\\normalsize\n\n")
                out_file.write("\section{" + section_title + "}\n\n")

            key: str; launch: Dict[str, Any]
            for key, launch in perform_obj.items():
                transformed_profit: Dict[str, List[Any]]; transformed_other: Dict[str, List[Any]]
                transformed_profit, transformed_other = transform_launch_info(launch, args)

                launch_data_profit: pd.DataFrame = pd.DataFrame.from_dict(transformed_profit)
                launch_data_other: pd.DataFrame = pd.DataFrame.from_dict(transformed_other)

                launch_tex_profit: str = launch_data_profit.to_latex(
                        float_format='% 4.2f', index=False, escape=True)
                launch_tex_other: str = launch_data_other.to_latex(
                        float_format='% 4.2f', index=False, escape=True)

                algo_key = rename_algo(key).replace("<", " ").replace(">", " ")
                out_file.write("Algorithm: {} \n\n".format(algo_key.replace("_", "\_")))
                out_file.write("\\footnotesize \n\n")

                out_file.write("\\begin{center}\n\n")
                out_file.write(launch_tex_profit)
                out_file.write("\n\n")
                out_file.write("\\end{center}\n\n")

                out_file.write("\\begin{center}\n\n")
                out_file.write(launch_tex_other)
                out_file.write("\n\n")
                out_file.write("\\end{center}\n\n")

                out_file.write("\\pagebreak \n\n")

    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


def process_docx(args: argparse.Namespace) -> None:
    """ Exports performance from storage to Microsoft Word. Long format.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    PEFORMANCE_JSON: str = "performance.json"
    doc: docx.Document = docx.Document()
    dataset_name: str
    for dataset_name in os.listdir(storage_path):
        if args.only is not None and dataset_name.strip() != args.only.strip():
            continue
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            perform_json_path: str = os.path.join(set_dir_path, PEFORMANCE_JSON)
            json_path: str
            for json_path in [perform_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            perform_obj: Dict[str, Any] = json.load(
                open(perform_json_path), object_pairs_hook=OrderedDict)
            doc.add_heading(make_dataset_title(dataset_name), level=1)
            key: str; launch: Dict[str, Any]
            for key, launch in perform_obj.items():
                transformed_profit: Dict[str, List[Any]]; transformed_other: Dict[str, List[Any]]
                transformed_profit, transformed_other = transform_launch_info(launch, args)
                launch_data_profit: pd.DataFrame = pd.DataFrame.from_dict(transformed_profit)
                launch_data_other: pd.DataFrame = pd.DataFrame.from_dict(transformed_other)
                algo_key = rename_algo(key).replace("<", " ").replace(">", " ")
                pandas2docx(launch_data_profit, doc, f" Algorithm: {algo_key} ", lvl=2)
                pandas2docx(launch_data_other, doc)
    doc.save(export_path)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Decides on the format and calls corresponding method.

    Args:
        args: Namespace with parsed CLI arguments.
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

