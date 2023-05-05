#!/usr/bin/env python3

import os
import sys
import json
import argparse
import shutil

from collections import OrderedDict

import pdb


def parse_arguments():
    description = "Extracts images for LaTeX usage."
    parser = argparse.ArgumentParser(description)

    parser.add_argument('-c', '--config', type=str, required=True,
            help='Path to extraction config.')
    parser.add_argument('-s', '--src', type=str, required=True,
            help='Path to source image folder.')
    parser.add_argument('-d', '--dst', type=str, required=True,
            help='Path to destination image folder.')

    args = parser.parse_args()
    return args


def main(args):
    config_path = os.path.abspath(args.config)
    assert os.path.exists(config_path) and os.path.isfile(config_path)
    with open(config_path) as f_json:
        data_config = json.load(f_json, object_pairs_hook=OrderedDict)

    PREFIX = "data_"
    set_names = data_config["filtersets"]

    file_std_keys = data_config["standard_keys"]
    file_lng_keys = data_config["long_keys"]

    spot_algo = data_config["spot_algo"]
    long_algo = data_config["long_algo"]
    
    src_path = os.path.abspath(args.src)
    dst_path = os.path.abspath(args.dst)
    
    if os.path.exists(dst_path):
        if not os.path.isdir(dst_path):
            raise ValueError("Destination is not dir!")
    else:
        os.makedirs(dst_path)

    spot_long_pairs = []
    for long_item in long_algo:
        for spot_item in spot_algo:
            spot_long_pairs.append(long_item + "_" + spot_item)
    
    for filtered_set_name in set_names:
        full_set_name = PREFIX + filtered_set_name
        dst_folder_path = os.path.join(dst_path, filtered_set_name)
        if not os.path.exists(dst_folder_path):
            os.makedirs(dst_folder_path)

        for template in file_std_keys:
            path_template = os.path.join(src_path, template)
            src_file_path = path_template.format(
                    full_set_name, filtered_set_name)
            if os.path.exists(src_file_path) and os.path.isfile(src_file_path):
                file_name = os.path.basename(src_file_path)
                dst_file_path = os.path.join(dst_folder_path, file_name)
                shutil.copy(src_file_path, dst_file_path)

        for algo_info in spot_long_pairs:
            for template in file_lng_keys:
                path_template = os.path.join(src_path, template)
                src_file_path = path_template.format(
                        full_set_name, filtered_set_name,
                        algo_info)
                if os.path.exists(src_file_path) and os.path.isfile(src_file_path):
                    file_name = os.path.basename(src_file_path)
                    dst_file_path = os.path.join(dst_folder_path, file_name)
                    shutil.copy(src_file_path, dst_file_path)


if __name__ == '__main__':
    args = parse_arguments()
    main(args)
