#!/usr/bin/env python3
""" Executable script. Reads events from input.txt and form timeline with event types and
real times. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Type
from typing import List

import os
import sys
import argparse
import pathlib
import logging

import pandas as pd
import xlsxwriter

if __name__ == '__main__':
    _file_path: pathlib.Path = pathlib.Path(__file__)
    sys.path.append(str(_file_path.absolute().parent))
    sys.path.append(str(_file_path.absolute().parent.parent))

from process.table_utils import pandas2xlsx_transposed

file_path: str = os.path.abspath(__file__)
module_path: str = os.path.join(os.path.dirname(file_path), "../data")
sys.path.append(module_path)

from generation.input_io import read_input_data
from generation.input_data import InputData


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Makes Event Timeline"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-d", "--dataset", type=str, required=True,
                        help="Path to dataset folder with input.txt")
    parser.add_argument("-x", "--export", type=str, required=True,
                        help="Path to folder to save image")
    args: argparse.Namespace = parser.parse_args()
    return args


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Reads events from input.txt and forms a timeline with
    event types and real times.

    Args:
        args: Namespace with parsed arguments.
    """
    INPUT_TXT: str = "input.txt"
    assert os.path.isdir(args.dataset)
    dataset_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(args.dataset)
    input_path: str = os.path.join(dataset_path, INPUT_TXT)
    export_dir: str = os.path.abspath(args.export)
    export_path: str = os.path.join(export_dir, "{}.xlsx".format(dataset_name))
    if not os.path.exists(input_path):
        logging.error("File input.txt not found.")
        return
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)

    input_data: InputData = read_input_data(input_path)
    EventType: Type[InputData.EventType] = InputData.EventType

    event_types: List[str] = list()
    event_real_time: List[str] = list()

    event: InputData.Event
    for event in input_data.array_events:
        if event.type_ == EventType.pricing:
            event_types.append("Pricing")
        elif event.type_ == EventType.cutoff:
            event_types.append("Cutoff")
        elif event.type_ == EventType.arrival:
            event_types.append("Arrival")
        else:
            raise ValueError("Unknown Event Type")
        real_time: str = "{:10.2f}".format(event.real_time)
        event_real_time.append(real_time)

    df: pd.DataFrame = pd.DataFrame.from_dict({
            'Type': event_types, 'Real Time': event_real_time})
    doc: xlsxwriter.Workbook = xlsxwriter.Workbook(export_path)
    pandas2xlsx_transposed(df, doc)
    doc.close()


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    args: argparse.Namespace = parse_arguments()
    main(args)

