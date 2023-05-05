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
from utils import rename_algo


def parse_arguments():
    description = "Exports comparision from storage. \n"
    parser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--storage", type=str, required=True,
            help="Path to storage")
    parser.add_argument("-x", "--export", type=str, required=True,
            help="Path to export place.")
    parser.add_argument("-a", "--add_title",  action='store_true',
            help="Add documentclass and etc.")
    parser.add_argument("--only", type=str, default=None,
            help="The only dataset to process.")
    parser.add_argument("--format", choices=['tex', 'docx'],
            required=True, help="Output Format.")
    args = parser.parse_args()
    return args


def transform_compare(src_obj):
    result = OrderedDict()

    WIN = "winner"
    LOS = "looser"
    CONF = "confidence"

    result[WIN] = list()
    result[LOS] = list()
    result[CONF] = list()

    for entry in src_obj:
        result[WIN].append(entry[WIN].replace("StrategicAlgorithm", "").replace(
            "<", "").replace(">","").replace(":", ""))
        result[WIN][-1] = rename_algo(result[WIN][-1])
        result[LOS].append(entry[LOS].replace("StrategicAlgorithm", "").replace(
            "<", "").replace(">","").replace(":", ""))
        result[LOS][-1] = rename_algo(result[LOS][-1])
        result[CONF].append(entry[CONF])

    return result


def process_tex(args):
    storage_path = os.path.abspath(args.storage)
    export_path = os.path.abspath(args.export)

    COMPARE_JSON = "compare.json"

    out_file = open(export_path, "w")

    if args.add_title:
        out_file.write("\\documentclass[9pt]{extarticle}\n")
        out_file.write("\\usepackage{booktabs,siunitx}\n")
        out_file.write(
                "\\usepackage[a4paper, left=3mm, top=3mm, bottom=3mm, right=3mm]{geometry}\n\n")
        out_file.write("\\begin{document}\n\n")
        out_file.write("\\footnotesize \n\n")

    for dataset_name in os.listdir(storage_path):
        if args.only is not None and args.only.strip() != dataset_name.strip():
            continue
        set_dir_path = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            compare_json_path = os.path.join(set_dir_path, COMPARE_JSON)

            for json_path in [compare_json_path]:
                assert os.path.exists(json_path), json_path
                assert os.path.isfile(json_path), json_path

            compare_obj = json.load(open(compare_json_path), object_pairs_hook=OrderedDict)
            transformed_cmp = transform_compare(compare_obj)
            pd_compare = pd.DataFrame.from_dict(transformed_cmp)
            tex_compare = pd_compare.to_latex(float_format='% 4.2f')

            out_file.write("\\footnotesize \n\n")
            out_file.write(tex_compare)
            out_file.write("\n\n")

    if args.add_title:
        out_file.write("\n\\end{document}\n\n")
    out_file.close()


def process_docx(args):
    storage_path = os.path.abspath(args.storage)
    export_path = os.path.abspath(args.export)

    COMPARE_JSON = "compare.json"

    doc = docx.Document()

    for dataset_name in os.listdir(storage_path):
        if args.only is not None and args.only.strip() != dataset_name.strip():
            continue
        set_dir_path = os.path.join(storage_path, dataset_name)
        if os.path.isdir(set_dir_path):
            compare_json_path = os.path.join(set_dir_path, COMPARE_JSON)

            for json_path in [compare_json_path]:
                assert os.path.exists(json_path), json_path
                assert os.path.isfile(json_path), json_path

            compare_obj = json.load(open(compare_json_path), object_pairs_hook=OrderedDict)
            transformed_cmp = transform_compare(compare_obj)
            pd_compare = pd.DataFrame.from_dict(transformed_cmp)
            pandas2docx(pd_compare, doc, 
                    heading=make_dataset_title(dataset_name), lvl=2)

    doc.save(export_path)


def main(args):
    if args.format == 'tex':
        process_tex(args)
    elif args.format == 'docx':
        process_docx(args)
    else:
        raise ValueError("Unknown format.")


if __name__ == '__main__':
    args = parse_arguments()
    main(args)

