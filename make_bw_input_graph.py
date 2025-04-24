#!/usr/bin/env python3
""" Executable script to create visualization
for input graph depicting vessel ways.
Black-and-white format, for journals. """

# Author: Aliaksandr Nekrashevich
# E-mail: aliaksandr.nekrashevich@queensu.ca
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

    geo2shape: Dict[int, str] = {
        0: 'circle', 1: 'diamond', 2: 'square', 3: 'triangle',
        4: 'hexagon', 5: 'parallelogram', 6: 'house', None: 'star'
    }
    geo2marker: Dict[int, str] = {
        0: 'o', 1: 'd', 2: 's', 3: '^', 4: 'h', 5: 'x', 6: 'p', None: '*'
    }
    id2style: List[str] = ['solid', 'dashed', 'dotted']
    id2width: List[int] = list(range(
        1, 2 + (len(input_data.array_vessels) + len(id2style)) // len(id2style)
    ))
    style_id: int = -1
    styles: List[str] = list()
    widths: List[int] = list()
    ship: InputData.VesselData
    for ship in input_data.array_vessels:
        style_id += 1
        width_id = style_id // 3
        capacity: int = ship.capacity
        way: List[int] = ship.way
        way = way + [way[0]]
        idx: int
        for idx in range(len(way)):
            if idx + 1 < len(way):
                edge_style: str = id2style[style_id % len(id2style)]
                edge_width: int = id2width[width_id % len(id2width)] * 2
                if way[idx] != way[idx + 1]:
                    graph.add_edge(way[idx], way[idx + 1],
                                   style=edge_style, penwidth=edge_width, label=capacity)
                    styles.append(edge_style)
                    widths.append(edge_width)

    pos: Any = graphviz_layout(graph)
    port: InputData.Port
    for port in input_data.array_ports:
        port_shape: str = geo2shape[port.geography]
        port_marker: str = geo2marker[port.geography]
        graph.nodes[port.id_]['shape'] = port_shape
        nx.draw_networkx_nodes(graph, pos, nodelist=[port.id_], node_shape=port_marker)
    nx.draw_networkx_edges(graph, pos, style=styles, width=10)

    export_path: str = os.path.abspath(args.export)
    if not os.path.exists(export_path):
        os.makedirs(export_path)
    export_dot: str = os.path.join(export_path, 'bw_{}.dot'.format(dataset_name))
    export_eps: str = os.path.join(export_path, 'bw_{}.eps'.format(dataset_name))
    write_dot(graph, export_dot)
    sp.call(['dot', '-Tps', export_dot, '-o', export_eps])


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    args: argparse.Namespace = parse_arguments()
    main(args)
