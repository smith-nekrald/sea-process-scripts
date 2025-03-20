#!/usr/bin/env python3
""" Exports general information from storage to LaTeX or MS Word. """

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


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Exports info from storage. \n"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str,
                        required=True, help="Path to storage")
    parser.add_argument("-x", "--export", type=str,
                        required=True, help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
                        help="Add documentclass and etc.")
    parser.add_argument("--format", choices=['tex', 'docx'],
                        required=True, help="Output Format.")
    parser.add_argument("--only", type=str, default=None,
                        help="The only dataset to process.")
    args: argparse.Namespace = parser.parse_args()
    return args


def transform_info(src_obj: Dict[str, Any]) -> Dict[str, List[Any]]:
    """ Transforms info from storage to a format for creating pandas DataFrame.

    Args:
        src_obj: Dictionary read from json in storage.

    Returns:
        The data in the format, compatible with creating pandas DataFrame.
    """
    result: Dict[str, List[Any]] = OrderedDict()
    KEY: str = "description"
    VALUE: str = "value"
    result[KEY] = list()
    result[VALUE] = list()
    key: str; value: Any
    for key, value in src_obj.items():
        result[KEY].append(key)
        value = round(value)
        value = int(value)
        result[VALUE].append(value)
    return result


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Decides on the required format (LaTeX or MS Word) and
    redirects to the corresponding function.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    if args.format == 'tex':
        process_tex(args)
    elif args.format == 'docx':
        process_docx(args)
    else:
        raise ValueError("Unknown format.")


def process_docx(args: argparse.Namespace) -> None:
    """ Exports dataset information from storage to Word Format.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    INFO_JSON: str = "info.json"
    doc: docx.Document = docx.Document()
    dataset_name: str
    for dataset_name in os.listdir(storage_path):
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if args.only is not None and dataset_name != args.only.strip():
            continue
        if os.path.isdir(set_dir_path):
            info_json_path: str = os.path.join(set_dir_path, INFO_JSON)
            json_path: str
            for json_path in [info_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            info_obj: Dict[str, Any] = json.load(
                open(info_json_path), object_pairs_hook=OrderedDict)
            transformed: Dict[str, List[Any]] = transform_info(info_obj)
            pd_info: pd.DataFrame = pd.DataFrame.from_dict(transformed)
            pandas2docx(
                    pd_info, doc, heading=make_dataset_title(dataset_name), lvl=2)
    doc.save(export_path)


def process_tex(args: argparse.Namespace) -> None:
    """ Exports dataset information from storage to LaTeX format.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    INFO_JSON: str = "info.json"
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
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if args.only is not None and dataset_name != args.only.strip():
            continue
        if os.path.isdir(set_dir_path):
            info_json_path: str = os.path.join(set_dir_path, INFO_JSON)
            json_path: str
            for json_path in [info_json_path]:
                assert os.path.exists(json_path), f"Not found: {json_path}!"
                assert os.path.isfile(json_path), f"Not a file:  {json_path}!"
            info_obj: Dict[str, Any] = json.load(
                open(info_json_path), object_pairs_hook=OrderedDict)
            transformed: Dict[str, List[Any]] = transform_info(info_obj)
            pd_info: pd.DataFrame = pd.DataFrame.from_dict(transformed)
            tex_info: str = pd_info.to_latex(
                    float_format='% 4.2f', index=False, escape=True)

            if args.add_title:
                section_title: str = make_dataset_title(dataset_name)
                out_file.write("\\normalsize\n\n")
                out_file.write(f"\section{" + section_title + "}\n\n")

            out_file.write("\\footnotesize \n\n")
            out_file.write(tex_info)
            out_file.write("\n\n")
    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    main(args)
