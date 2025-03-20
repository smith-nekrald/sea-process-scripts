#!/usr/bin/env python3
""" Executable script for creating tables with algorithm performance comparison. Both
Microsoft Word and LaTeX formats are supported. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import List
from typing import Any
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
from process.make_table.utils import make_dataset_title
from process.make_table.utils import rename_algo


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Exports comparision from storage. \n"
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
    args: argparse.Namespace = parser.parse_args()
    return args


def transform_compare(src_obj: List[Dict[str, Any]]) -> Dict[str, List[Any]]:
    """ Converts comparison information into the format compatible with DataFrame creation.

    Args:
        src_obj:  Original object, read from json.

    Returns:
        The format compatible with creating the pandas DataFrame.
    """
    WIN: str = "winner"
    LOS: str = "looser"
    CONF: str = "confidence"

    result: Dict[str, List[Any]] = OrderedDict()
    result[WIN] = list()
    result[LOS] = list()
    result[CONF] = list()

    entry: Dict[str, Any]
    for entry in src_obj:
        result[WIN].append(entry[WIN].replace("StrategicAlgorithm", "").replace(
            "Algorithm", "").replace("<", "").replace(">","").replace(":", ""))
        result[WIN][-1] = rename_algo(result[WIN][-1])
        result[LOS].append(entry[LOS].replace("StrategicAlgorithm", "").replace(
            "Algorithm", "").replace( "<", "").replace(">","").replace(":", ""))
        result[LOS][-1] = rename_algo(result[LOS][-1])
        result[CONF].append(entry[CONF])
    return result


def process_tex(args: argparse.Namespace) -> None:
    """ Creates the desired result (algorithm performance comparison) in LaTex format.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    COMPARE_JSON: str = "compare.json"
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
        if args.only is not None and args.only.strip() != dataset_name.strip():
            continue
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            compare_json_path: str = os.path.join(set_dir_path, COMPARE_JSON)

            json_path: str
            for json_path in [compare_json_path]:
                assert os.path.exists(json_path), json_path
                assert os.path.isfile(json_path), json_path

            compare_obj: List[Dict[str, Any]] = json.load(
                open(compare_json_path), object_pairs_hook=OrderedDict)
            transformed_cmp: Dict[str, List[Any]] = transform_compare(compare_obj)
            pd_compare: pd.DataFrame = pd.DataFrame.from_dict(transformed_cmp)
            tex_compare: str = pd_compare.to_latex(
                    float_format='% 4.2f', escape=True, index=False)

            if args.add_title:
                section_title: str = make_dataset_title(dataset_name)
                out_file.write("\\normalsize\n\n")
                out_file.write("\section{" + section_title + "}\n\n")

            out_file.write("\\footnotesize \n\n")
            out_file.write(tex_compare)
            out_file.write("\n\n")

    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


def process_docx(args: argparse.Namespace) -> None:
    """ Creates the desired result (performance comparison) in DocX format.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    COMPARE_JSON: str = "compare.json"
    doc: docx.Document = docx.Document()

    dataset_name: str
    for dataset_name in os.listdir(storage_path):
        if args.only is not None and args.only.strip() != dataset_name.strip():
            continue
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            compare_json_path: str = os.path.join(set_dir_path, COMPARE_JSON)

            json_path: str
            for json_path in [compare_json_path]:
                assert os.path.exists(json_path), json_path
                assert os.path.isfile(json_path), json_path

            compare_obj: List[Dict[str, Any]] = json.load(
                open(compare_json_path), object_pairs_hook=OrderedDict)
            transformed_cmp: Dict[str, List[Any]] = transform_compare(compare_obj)
            pd_compare: pd.DataFrame = pd.DataFrame.from_dict(transformed_cmp)
            pandas2docx(pd_compare, doc, heading=make_dataset_title(dataset_name), lvl=2)

    doc.save(export_path)


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Decides on the required result (LaTeX or Word) and calls
    the corresponding document.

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
