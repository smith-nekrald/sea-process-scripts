#!/usr/bin/env python3
""" Executable script. Creates tables with sets and variable counts. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import TextIO
from typing import Tuple
from typing import List
from typing import Union
from typing import Dict
from typing import Any

import os
import sys
import json
import pathlib
import argparse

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
    """ Define and parse CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Create set table. \n"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str,
                        required=True, help="Path to storage")
    parser.add_argument("-x", "--export", type=str,
                        required=True, help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
                        help="Add documentclass and etc.")
    parser.add_argument("--format", choices=['tex', 'docx'],
                        required=True, help="Output Format.")
    args: argparse.Namespace = parser.parse_args()
    return args


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Decides on the format and calls corresponding function.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    if args.format == 'tex':
        process_tex(args)
    elif args.format == 'docx':
        process_docx(args)
    else:
        raise ValueError("Unknown format")


def process_docx(args: argparse.Namespace) -> None:
    """ Exports information to Word. Information consists of set names and variable counts.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    doc: docx.Document = docx.Document()
    df: pd.DataFrame; export_path: str
    df, export_path = make_df(args)
    pandas2docx(df, doc)
    doc.save(export_path)


def process_tex(args: argparse.Namespace) -> None:
    """ Exports information to LaTeX. Information consists of set names and variable counts.

    Args:
        args: Namespace with parsed arguments.
    """
    df: pd.DataFrame; export_path: str
    df, export_path = make_df(args)
    out_file: TextIO = open(export_path, "w")
    if args.add_title:
        out_file.write("\\documentclass[9pt]{extarticle}\n")
        out_file.write("\\usepackage{booktabs,siunitx}\n")
        out_file.write(
                "\\usepackage[a4paper, left=3mm, top=3mm, bottom=3mm, right=3mm]{geometry}\n\n")
        out_file.write("\\begin{document}\n\n")
        out_file.write("\\footnotesize \n\n")
    tex_info: str = df.to_latex(float_format='% 4.2f', index=False, escape=True)
    out_file.write(tex_info)
    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


def make_df(args: argparse.Namespace) -> Tuple[pd.DataFrame, str]:
    """ Creates dataframe from info.json. Dataframe contains set names and variable counts.

    Args:
        args: Namespace with parsed arguments.

    Returns:
        Tuple with two elements. The first entry is dataframe,
        the second entry is dataset name.
    """
    storage_path: str = os.path.abspath(args.storage)
    export_path: str = os.path.abspath(args.export)
    INFO_JSON: str = "info.json"

    set_names: List[str] = list()
    var_counts: List[Union[str, float, int]] = list()

    dataset_name: str
    for dataset_name in os.listdir(storage_path):
        set_dir_path: str = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            info_json_path: str = os.path.join(set_dir_path, INFO_JSON)
            json_path: str
            for json_path in [info_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            info_obj: Dict[str, Any] = json.load(
                    open(info_json_path), object_pairs_hook=OrderedDict)
            count: Union[str, int, float] = info_obj['primal_variable_count']
            set_names.append(make_dataset_title(dataset_name))
            var_counts.append(count)
    df: pd.DataFrame = pd.DataFrame.from_dict(
        {'Set Name': set_names, 'Var Count': var_counts})
    return df, export_path


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    main(args)
