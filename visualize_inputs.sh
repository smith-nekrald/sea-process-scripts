#!/usr/bin/env bash

# Script for input visualizations. Forms input graph and event timeline.

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queenu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

set -uexo pipefail

script_path=`readlink -f "${BASH_SOURCE[0]}"`
script_dir=`dirname "$script_path"`

code_root=`readlink -f "$script_dir"/..`
experiment_root="${code_root}/experiment"
presets_root="$code_root/presets"
export_root="${experiment_root}/export"


source "$presets_root"/data_lists.sh
declare dataset_list
items=( "${dataset_list[@]}" )


folder_path="${experiment_root}/datasets"

for set_name in "${items[@]}"; do
    if [ -d "$folder_path"/"$set_name" ]; then
        $script_dir/make_color_input_graph.py -d $folder_path/$set_name -x "${export_root}"/graphs
        $script_dir/make_bw_input_graph.py -d $folder_path/$set_name -x "${export_root}"/graphs
        $script_dir/make_timeline.py -d $folder_path/$set_name -x "${export_root}"/timeline
    fi
done

