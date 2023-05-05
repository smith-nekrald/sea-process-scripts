import argparse
import os
import sys
import json

from collections import OrderedDict


def rename_algo(algo):
    algo = algo.replace("StrategicAlgorithm:<", "")
    algo = algo.replace(">", "")
    algo = algo.replace(",", "\n")
    algo = algo.replace("det_cut_plane", "dcp")
    algo = algo.replace("_spot", "")
    algo = algo.replace("_allotment", "")
    algo = algo.replace("benders", "brs")
    return algo


def general_argument_parse(description):
    parser = argparse.ArgumentParser(description)

    parser.add_argument("-d", "--dataset", type=str, required=True,
            help="Path to dataset folder in storage")
    parser.add_argument("-x", "--export", type=str, required=True,
            help="Path to export folder")

    args = parser.parse_args()
    return args


def read_summary(args, trg_json):
    set_path = os.path.abspath(args.dataset)
    dataset_name = os.path.basename(set_path).replace("data_", "")
    export_path = os.path.abspath(args.export)
    if not os.path.exists(export_path):
        os.makedirs(export_path)

    json_path = os.path.join(set_path, trg_json)
    summary = None
    if os.path.exists(json_path):
        with open(json_path) as f_json:
            summary = json.load(f_json, object_pairs_hook=OrderedDict)
    return summary, dataset_name, export_path


def make_dataset_title(folder_name):
    if "/" in folder_name or "\\" in folder_name:
        raise ValueError("Wrong folder name format!")
    set_type, demand_type, port_cnt, vessel_cnt = None, None, None, None
    if folder_name.startswith("data_"):
        folder_name = folder_name.replace("data_", "")
    tokens = folder_name.strip().split("_")
    set_type = tokens[0].capitalize()
    port_cnt = tokens[2]
    vessel_cnt = tokens[4]
    demand_type = tokens[-2].capitalize()
    result_template = "{}-P{}-V{}-{}"
    return result_template.format(
            set_type, port_cnt, vessel_cnt, demand_type)
    

def config_seaborn(sns):
    sns.set(font_scale=1.5)

