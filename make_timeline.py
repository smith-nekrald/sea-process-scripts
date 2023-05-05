#!/usr/bin/env python3

import os
import sys
import argparse
import json
import shutil
import docx

import networkx as nx
import matplotlib.pyplot as plt

from collections import OrderedDict

file_path = os.path.abspath(__file__)
module_path = os.path.join(os.path.dirname(file_path), "../data")
sys.path.append(module_path)

from generation.input_io import read_input_data
from generation.input_data import InputData

from networkx.drawing.nx_agraph import write_dot
from networkx.drawing.nx_agraph import graphviz_layout

import subprocess as sp
from table_utils import pandas2xlsx_transposed
from make_table.utils import rename_algo
from make_table.utils import make_dataset_title

import pandas as pd
import xlsxwriter


def parse_arguments():
    description = "Makes Event Timeline"
    parser = argparse.ArgumentParser(description)
    parser.add_argument("-d", "--dataset", type=str, required=True,
            help="Path to dataset folder with input.txt")
    parser.add_argument("-x", "--export", type=str, required=True,
            help="Path to folder to save image")
    args = parser.parse_args()
    return args


def main(args):
    INPUT_TXT = "input.txt"

    assert os.path.isdir(args.dataset)
    dataset_path = os.path.abspath(args.dataset)
    dataset_name = os.path.basename(args.dataset)
    input_path = os.path.join(dataset_path, INPUT_TXT)
    export_dir = os.path.abspath(args.export)
    export_path = os.path.join(export_dir, "{}.xlsx".format(dataset_name))
    if not os.path.exists(input_path):
        print("File input.txt not found.")
        return
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)

    input_data = read_input_data(input_path)

    EventType = InputData.EventType

    event_types = []
    event_real_time = []

    for event in input_data.array_events:
        if event.type_ == EventType.pricing:
            event_types.append("Pricing")
        elif event.type_ == EventType.cutoff:
            event_types.append("Cutoff")
        elif event.type_ == EventType.arrival:
            event_types.append("Arrival")
        else:
            raise ValueError("Unknown Event Type")
        real_time = "{:10.2f}".format(event.real_time)
        event_real_time.append(real_time)

    df = pd.DataFrame.from_dict(
        {
            'Type' : event_types,
            'Real Time' : event_real_time
        }
    )
    doc = xlsxwriter.Workbook(export_path)
    pandas2xlsx_transposed(df, doc,
            heading=make_dataset_title(dataset_name))
    doc.close()


if __name__ == '__main__':
    args = parse_arguments()
    main(args)

