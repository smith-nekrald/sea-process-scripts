#!/usr/bin/env python3
import os
import sys
import json
import argparse

from collections import OrderedDict

import pandas as pd
import docx

from utils import pandas2docx
from utils import make_dataset_title



def parse_arguments():
    description = "Create set table. \n"
    parser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str, required=True,
            help="Path to storage")
    parser.add_argument("-x", "--export", type=str, required=True,
            help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
            help="Add documentclass and etc.")
    parser.add_argument("--format", choices=['tex', 'docx'],
            required=True, help="Output Format.")
    args = parser.parse_args()
    return args


def main(args):
    if args.format == 'tex':
        process_tex(args)
    elif args.format == 'docx':
        process_docx(args)
    else:
        raise ValueError("Unknown format")


def process_docx(args):
    doc = docx.Document()
    df, export_path = make_df(args)
    pandas2docx(df, doc)
    doc.save(export_path)


def process_tex(args):
    df, export_path = make_df(args)
    out_file = open(export_path, "w")
    if args.add_title:
        out_file.write("\\documentclass[9pt]{extarticle}\n")
        out_file.write("\\usepackage{booktabs,siunitx}\n")
        out_file.write(
                "\\usepackage[a4paper, left=3mm, top=3mm, bottom=3mm, right=3mm]{geometry}\n\n")
        out_file.write("\\begin{document}\n\n")
        out_file.write("\\footnotesize \n\n")
    tex_info = df.to_latex(float_format='% 4.2f')
    out_file.write(tex_info)
    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


def make_df(args):
    storage_path = os.path.abspath(args.storage)
    export_path = os.path.abspath(args.export)
    INFO_JSON = "info.json"

    set_names = []
    var_counts = []

    for dataset_name in os.listdir(storage_path):
        set_dir_path = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            info_json_path = os.path.join(set_dir_path, INFO_JSON)
            for json_path in [info_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            info_obj = json.load(
                    open(info_json_path), object_pairs_hook=OrderedDict)
            count = info_obj['primal_variable_count']
            set_names.append(make_dataset_title(dataset_name))
            var_counts.append(count)
    df = pd.DataFrame.from_dict({'Set Name' : set_names, 'Var Count' : var_counts})
    return df, export_path


if __name__ == '__main__':
    args = parse_arguments()
    main(args)

