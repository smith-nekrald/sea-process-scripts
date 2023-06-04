#!/usr/bin/env python3
""" Executable script to extract images for LaTeX usage. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import TextIO
from typing import Dict
from typing import Any
from typing import List

import os
import json
import argparse
import shutil

from collections import OrderedDict


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Extracts images for LaTeX usage."
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument('-c', '--config', type=str, required=True,
                        help='Path to extraction config.')
    parser.add_argument('-s', '--src', type=str, required=True,
                        help='Path to source image folder.')
    parser.add_argument('-d', '--dst', type=str, required=True,
                        help='Path to destination image folder.')
    args: argparse.Namespace = parser.parse_args()
    return args


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Extracts images for further LaTeX usage.

    Args:
        args: Namespace with parsed arguments.
    """
    config_path: str = os.path.abspath(args.config)
    assert os.path.exists(config_path) and os.path.isfile(config_path)
    f_json: TextIO
    with open(config_path) as f_json:
        data_config: Dict[str, Any] = json.load(f_json, object_pairs_hook=OrderedDict)

    PREFIX: str = "data_"
    set_names: List[str] = data_config["filtersets"]

    file_std_keys: List[str] = data_config["standard_keys"]
    file_lng_keys: List[str] = data_config["long_keys"]

    spot_algo: List[str] = data_config["spot_algo"]
    long_algo: List[str] = data_config["long_algo"]
    
    src_path: str = os.path.abspath(args.src)
    dst_path: str = os.path.abspath(args.dst)
    
    if os.path.exists(dst_path):
        if not os.path.isdir(dst_path):
            raise ValueError("Destination is not dir!")
    else:
        os.makedirs(dst_path)

    spot_long_pairs: List[str] = list()
    long_item: str; spot_item: str
    for long_item in long_algo:
        for spot_item in spot_algo:
            spot_long_pairs.append(long_item + "_" + spot_item)

    filtered_set_name: str
    for filtered_set_name in set_names:
        full_set_name = PREFIX + filtered_set_name
        dst_folder_path = os.path.join(dst_path, filtered_set_name)
        if not os.path.exists(dst_folder_path):
            os.makedirs(dst_folder_path)

        template: str
        for template in file_std_keys:
            path_template: str = os.path.join(src_path, template)
            src_file_path: str = path_template.format(
                    full_set_name, filtered_set_name)
            if os.path.exists(src_file_path) and os.path.isfile(src_file_path):
                file_name: str = os.path.basename(src_file_path)
                dst_file_path: str = os.path.join(dst_folder_path, file_name)
                shutil.copy(src_file_path, dst_file_path)

        algo_info: str
        for algo_info in spot_long_pairs:
            template: str
            for template in file_lng_keys:
                path_template: str = os.path.join(src_path, template)
                src_file_path: str = path_template.format(
                        full_set_name, filtered_set_name, algo_info)
                if os.path.exists(src_file_path) and os.path.isfile(src_file_path):
                    file_name: str = os.path.basename(src_file_path)
                    dst_file_path: str = os.path.join(dst_folder_path, file_name)
                    shutil.copy(src_file_path, dst_file_path)


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    main(args)
