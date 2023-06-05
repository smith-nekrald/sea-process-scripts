#!/usr/bin/env python3
""" Executable script to add InputData information from input.txt to storage. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import TextIO
from typing import Dict
from typing import Any
from typing import Type

import os
import sys
import argparse
import json
import shutil
import logging

from collections import OrderedDict

file_path: str = os.path.abspath(__file__)
module_path: str = os.path.join(os.path.dirname(file_path), "../data/")
sys.path.append(module_path)

from generation.input_io import read_input_data
from generation.input_data import InputData


def parse_arguments() -> argparse.Namespace:
    """ Defines and parses CLI arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    description: str = "Adds dataset info. \n"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-d", "--dataset", type=str, required=True,
                        help="Path to dataset folder with input.txt")
    parser.add_argument("-s", "--storage", type=str, required=True,
                        help="Path to storage")
    parser.add_argument("-f", "--force", action="store_true",
                        help="Erase last json if found")
    args: argparse.Namespace = parser.parse_args()
    return args


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Parses information from input.txt and stores into storage
    to info.json.

    Args:
        args: Namespace with parsed CLI arguments.
    """
    INPUT_TXT: str = "input.txt"
    SET_INFO_FILE: str = "info.json"

    assert os.path.isdir(args.dataset)
    dataset_path: str = os.path.abspath(args.dataset)
    input_path: str = os.path.join(dataset_path, INPUT_TXT)
    if not os.path.exists(input_path):
        logging.error(f"File input.txt not found: {input_path}.")
        return

    assert os.path.exists(input_path)
    storage_path: str = os.path.abspath(args.storage)
    if not os.path.exists(storage_path):
        os.makedirs(storage_path)
    set_name: str = os.path.basename(dataset_path)
    set_place: str = os.path.join(storage_path, set_name)
    if not os.path.exists(set_place):
        os.makedirs(set_place)
    assert os.path.isdir(set_place)

    set_info_path: str = os.path.join(set_place, SET_INFO_FILE)
    if args.force:
        if os.path.exists(set_info_path):
            if os.path.isfile(set_info_path):
                os.remove(set_info_path)
            elif os.path.isdir(set_info_path):
                shutil.rmtree(set_info_path)
            else:
                raise RuntimeError("Unknown type of object.")

    if os.path.exists(set_info_path):
        assert os.path.isfile(set_info_path)
        return

    input_data: InputData = read_input_data(input_path)

    data: Dict[str, Any] = OrderedDict()
    data["port_count"] = len(input_data.array_ports)
    data["vessel_count"] = len(input_data.array_vessels)
    data["arc_count" ] = len(input_data.array_arcs)
    data["allotment_count"] = len(input_data.array_allotments)
    data["itineraries_count"] = len(input_data.array_itineraries)
    data["event_count"] = len(input_data.array_itineraries)

    INF: float = 1e100
    min_event_time: float = INF
    max_event_time: float = -INF
    min_cutoff_time: float = INF

    n_pricing_events: int = 0
    n_cutoff_events: int = 0
    n_arrival_events: int = 0

    EventType: Type[InputData.EventType] = InputData.EventType

    n_pricing_decisions: int = 0
    event: InputData.Event
    for event in input_data.array_events:
        real_time: float = event.real_time
        min_event_time = min(real_time, min_event_time)
        max_event_time = max(real_time, max_event_time)
        if event.type_ is EventType.pricing:
            n_pricing_events += 1
            n_pricing_decisions += len(event.related_itinerary_ids)
        elif event.type_ is EventType.cutoff:
            n_cutoff_events += 1
            min_cutoff_time = min(min_cutoff_time, real_time)
        elif event.type_ is EventType.arrival:
            n_arrival_events += 1
        else:
            raise ValueError("Unknown event type!")

    data["min_event_time"] = min_event_time
    data["max_event_time"] = max_event_time
    data["min_cutoff_time"] = min_cutoff_time
    data["time_spread"] = max_event_time - min_event_time
    data["time_before_shipping"] = min_cutoff_time - min_event_time
    data["pricing_events_count"] = n_pricing_events
    data["cutoff_events_count" ] = n_cutoff_events
    data["arrival_events_count"] = n_arrival_events
    data["pricing_decisions_count" ] = n_pricing_decisions

    n_travel_arcs: int = 0
    ArcType: Type[InputData.ArcType] = InputData.ArcType
    arc: InputData.Arc
    for arc in input_data.array_arcs:
        if arc.type_ is ArcType.travel:
            n_travel_arcs += 1

    data["travel_arcs_count"] = n_travel_arcs
    data["dual_variable_count"] = n_travel_arcs + len(input_data.array_itineraries)
    data["primal_variable_count"] = (
            len(input_data.array_allotments)  # u^i
            + len(input_data.array_allotment_entries) # Q_r^i
            + n_pricing_decisions # p_r^i
            + len(input_data.array_itineraries) * 2 # Q_i & Z_i
            + n_arrival_events # off-hiring y_t
    )

    f_info: TextIO
    with open(set_info_path, "w") as f_info:
        json.dump(data, f_info, indent=4)


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    args: argparse.Namespace = parse_arguments()
    main(args)

