""" Commonly used methods for creating images. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Any
from typing import List
from typing import Tuple
from typing import Dict
from typing import Optional
from typing import TextIO

import argparse
import os
import json

from collections import OrderedDict


def rename_algo(algo: str) -> str:
    """ Makes algorithm name shorter and more readable.

    Args:
        algo: The name of the algorithm (original).

    Returns:
        The modified algorithm name.
    """
    algo = algo.replace("StrategicAlgorithm:<", "")
    algo = algo.replace("Algorithm:<", "")
    algo = algo.replace(">", "")
    algo = algo.replace(",", "\n")
    algo = algo.replace("det_cut_plane", "dcp")
    algo = algo.replace("_spot", "")
    algo = algo.replace("_allotment", "")
    algo = algo.replace("benders", "brs")
    return algo


def general_argument_parse(description: str) -> argparse.Namespace:
    """ Sets CLI argument description and defines commonly required CLI arguments.

    Args:
        description: The description to set for the parser.

    Returns:
        Namespace with parsed arguments.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-d", "--dataset", type=str, required=True,
                        help="Path to dataset folder in storage")
    parser.add_argument("-x", "--export", type=str, required=True,
                        help="Path to export folder")
    args: argparse.Namespace = parser.parse_args()
    return args


def read_summary(args: argparse.Namespace, trg_json: str) -> Tuple[Dict[str, Any], str, str]:
    """ Reads summary from json.

    Args:
        args: Namespace with parsed arguments.
        trg_json: Name of json file to read.

    Returns:
        Triple. The first entry is the object read from json. The second entry is dataset
            name, the third is the path to the export location.
    """
    set_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(set_path).replace("data_", "")
    export_path: str = os.path.abspath(args.export)
    if not os.path.exists(export_path):
        os.makedirs(export_path)
    json_path: str = os.path.join(set_path, trg_json)
    summary: Optional[Dict[str, Any]] = None
    if os.path.exists(json_path):
        f_json: TextIO
        with open(json_path) as f_json:
            summary = json.load(f_json, object_pairs_hook=OrderedDict)
    return summary, dataset_name, export_path


def make_dataset_title(folder_name: str) -> str:
    """ Creates dataset title by folder name.

    Args:
        folder_name: The name of the dataset folder.

    Returns:
        The dataset title.
    """
    if "/" in folder_name or "\\" in folder_name:
        raise ValueError("Wrong folder name format!")
    if folder_name.startswith("data_"):
        folder_name = folder_name.replace("data_", "")
    tokens: List[str] = folder_name.strip().split("_")
    set_type: str = tokens[0].capitalize()
    port_cnt: str = tokens[2]
    vessel_cnt: str = tokens[4]
    demand_type: str= tokens[-2].capitalize()
    result_template: str = "{}-P{}-V{}-{}"
    return result_template.format(set_type, port_cnt, vessel_cnt, demand_type)


def config_seaborn(sns: Any) -> None:
    """ Common configuration for seaborn plot module.

    Args:
        sns: Simplified name for imported seaborn.
    """
    sns.set(font_scale=1.5)
