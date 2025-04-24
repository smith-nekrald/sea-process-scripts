#!/usr/bin/env python3
""" Executable script to create visualization for input graph
depicting vessel ways. In color, for presentations.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Dict
from typing import List
from typing import Any

import os
import sys
import argparse
import logging
import subprocess as sp

import networkx as nx
from networkx.drawing.nx_agraph import write_dot
from networkx.drawing.nx_agraph import graphviz_layout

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
    description: str = "Visualizes Input Graph"
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-d", "--dataset", type=str, required=True,
                        help="Path to dataset folder with input.txt")
    parser.add_argument("-x", "--export", type=str, required=True,
                        help="Path to folder to save image")
    args: argparse.Namespace = parser.parse_args()
    return args


def main(args: argparse.Namespace) -> None:
    """ Executable entry point. Reads InputData from input.txt and creates graph
    depicting vessel routes.

    Args:
        args: Namespace with parsed arguments.
    """
    INPUT_TXT: str = "input.txt"

    assert os.path.isdir(args.dataset)
    dataset_path: str = os.path.abspath(args.dataset)
    dataset_name: str = os.path.basename(args.dataset)
    input_path: str = os.path.join(dataset_path, INPUT_TXT)
    if not os.path.exists(input_path):
        logging.error("File input.txt not found.")
        return

    input_data: InputData = read_input_data(input_path)
    port_count: int = len(input_data.array_ports)

    graph: nx.MultiDiGraph = nx.MultiDiGraph()
    graph.add_nodes_from(list(range(port_count)))

    geo2color: Dict[int, str] = {
            0: 'red', 1: 'blue', 2: 'green', 3: 'yellow', 4: 'black',
            5: 'brown', 6: 'white', None: 'red'}

    id2color: List[str] = ['red', 'green', 'blue',  'black',
                           'brown', 'pink', 'violet', 'yellow']

    color_id: int = -1
    colors: List[str] = list()
    ship: InputData.VesselData
    for ship in input_data.array_vessels:
        color_id += 1
        capacity: int = ship.capacity
        way: List[int] = ship.way
        way = way + [way[0]]
        idx: int
        for idx in range(len(way)):
            if idx + 1 < len(way):
                edge_color: str = id2color[color_id % len(id2color)]
                if way[idx] != way[idx + 1]:
                    graph.add_edge(way[idx], way[idx + 1], color=edge_color, label=capacity)
                    colors.append(edge_color)

    pos: Any = graphviz_layout(graph)
    port: InputData.Port
    for port in input_data.array_ports:
        port_color: str = geo2color[port.geography]
        graph.nodes[port.id_]['color'] = port_color
        nx.draw_networkx_nodes(graph, pos, nodelist=[port.id_], node_color=port_color)
    nx.draw_networkx_edges(graph, pos, edge_color=colors)

    export_path: str = os.path.abspath(args.export)
    if not os.path.exists(export_path):
        os.makedirs(export_path)
    export_dot: str = os.path.join(export_path, 'clr_{}.dot'.format(dataset_name))
    export_eps: str = os.path.join(export_path, 'clr_{}.eps'.format(dataset_name))
    write_dot(graph, export_dot)
    sp.call(['dot', '-Tps', export_dot, '-o', export_eps])


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    args: argparse.Namespace = parse_arguments()
    main(args)
