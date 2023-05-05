#!/usr/bin/env python3
import os
import sys
import json
import argparse

from collections import OrderedDict

import pandas as pd
import docx

from utils import pandas2docx
from utils import rename_algo
from utils import make_dataset_title


def parse_arguments():
    description = "Exports info from storage. \n"
    parser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str, required=True,
            help="Path to storage")
    parser.add_argument("-x", "--export", type=str, required=True,
            help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
            help="Add documentclass and etc.")
    parser.add_argument("--format", choices=['tex', 'docx'],
            required=True, help="Output Format.")
    parser.add_argument("--only", type=str, default=None,
            help="The only dataset to process.")
    args = parser.parse_args()
    return args


def transform_info(src_obj):
    result = OrderedDict()
    KEY = "description"
    VALUE = "value"
    result[KEY] = list()
    result[VALUE] = list()
    for key, value in src_obj.items():
        result[KEY].append(key)
        value = round(value)
        value = int(value)
        result[VALUE].append(value)
    return result


def main(args):
    if args.format == 'tex':
        process_tex(args)
    elif args.format == 'docx':
        process_docx(args)
    else:
        raise ValueError("Unknown format.")


def process_docx(args):
    storage_path = os.path.abspath(args.storage)
    export_path = os.path.abspath(args.export)
    INFO_JSON = "info.json"
    doc = docx.Document()
    for dataset_name in os.listdir(storage_path):
        set_dir_path = os.path.join(storage_path, dataset_name)
        if args.only != None and dataset_name != args.only.strip():
            continue
        if os.path.isdir(set_dir_path):
            info_json_path = os.path.join(set_dir_path, INFO_JSON)
            for json_path in [info_json_path]:
                assert os.path.exists(json_path)
                assert os.path.isfile(json_path)
            info_obj = json.load(open(info_json_path), object_pairs_hook=OrderedDict)
            transformed = transform_info(info_obj)
            pd_info = pd.DataFrame.from_dict(transformed)
            pandas2docx(pd_info, doc,
                    heading=make_dataset_title(dataset_name), lvl=2)
    doc.save(export_path)


def process_tex(args):
    storage_path = os.path.abspath(args.storage)
    export_path = os.path.abspath(args.export)
    INFO_JSON = "info.json"
    out_file = open(export_path, "w")
    if args.add_title:
        out_file.write("\\documentclass[9pt]{extarticle}\n")
        out_file.write("\\usepackage{booktabs,siunitx}\n")
        out_file.write(
                "\\usepackage[a4paper, left=3mm, top=3mm, bottom=3mm, right=3mm]{geometry}\n\n")
        out_file.write("\\begin{document}\n\n")
        out_file.write("\\footnotesize \n\n")

    for dataset_name in os.listdir(storage_path):
        set_dir_path = os.path.join(storage_path, dataset_name)
        if args.only != None and dataset_name != args.only.strip():
            continue
        if os.path.isdir(set_dir_path):
            info_json_path = os.path.join(set_dir_path, INFO_JSON)
            for json_path in [info_json_path]:
                assert os.path.exists(json_path), f"Not found: {json_path}!"
                assert os.path.isfile(json_path), f"Not a file:  {json_path}!"
            info_obj = json.load(open(info_json_path), object_pairs_hook=OrderedDict)
            transformed = transform_info(info_obj)
            pd_info = pd.DataFrame.from_dict(transformed)
            tex_info = pd_info.to_latex(float_format='% 4.2f')
            out_file.write("\\footnotesize \n\n")
            out_file.write(tex_info)
            out_file.write("\n\n")
    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


if __name__ == '__main__':
    args = parse_arguments()
    main(args)

