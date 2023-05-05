#!/usr/bin/env python3

import os
import sys
import argparse
import json
import shutil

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


def parse_arguments():
    description = "Visualizes Input Graph"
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
    if not os.path.exists(input_path):
        print("File input.txt not found.")
        return

    input_data = read_input_data(input_path)
    port_count = len(input_data.array_ports)
    vessel_count = len(input_data.array_vessels)

    G = nx.MultiDiGraph()
    G.add_nodes_from(list(range(port_count)))

    geo2color = {
            0 : 'red',
            1 : 'blue',
            2 : 'green',
            3 : 'yellow',
            4 : 'black',
            5 : 'brown',
            6 : 'white',
            None : 'red'
   }

    id2color = ['red', 'green', 'blue',  'black', 'brown', 'pink', 'violet', 'yellow']

    color_id = -1
    colors = []
    for ship in input_data.array_vessels:
        color_id += 1
        capacity = ship.capacity
        way = ship.way
        way = way + [way[0]]
        for idx in range(len(way)):
            if idx + 1 < len(way):
                edge_color = id2color[color_id % len(id2color)]
                if way[idx] != way[idx + 1]:
                    G.add_edge(way[idx], way[idx + 1], color=edge_color, label=capacity)
                    colors.append(edge_color)

    pos = graphviz_layout(G)
    for port in input_data.array_ports:
        port_color = geo2color[port.geography]
        G.nodes[port.id_]['color'] = port_color
        nx.draw_networkx_nodes(G, pos,
                nodelist=[port.id_],
                node_color=port_color)

    nx.draw_networkx_edges(G, pos, edge_color=colors)

    export_path = os.path.abspath(args.export)
    if not os.path.exists(export_path):
        os.makedirs(export_path)
    export_dot = os.path.join(export_path, '{}.dot'.format(dataset_name))
    export_png = os.path.join(export_path, '{}.png'.format(dataset_name))
    write_dot(G, export_dot)
    sp.call(['dot', '-Tpng', export_dot, '-o', export_png])

if __name__ == '__main__':
    args = parse_arguments()
    main(args)

