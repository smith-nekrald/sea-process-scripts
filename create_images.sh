#!/usr/bin/env bash

# Bash script to create images based on the information accumulated in storage.

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

set -uexo pipefail

script_path=`readlink -f "${BASH_SOURCE[0]}"`
script_dir=`dirname "$script_path"`

code_root=`readlink -f "$script_dir"/..`
experiment_root="${code_root}/experiment"
storage_root="$experiment_root/storage"
export_root="${experiment_root}/export"

for dataset_path in "$storage_root"/*/ 
do
    dataset=`basename "$dataset_path"` 
    mkdir -p "$export_root"/images/"$dataset"/{behavior,box,bar}
    mkdir -p "$export_root"/images/"$dataset"/{convergence,predicted_obtained,timing}
    "$script_dir"/img_make/predicted_obtained_plot.py -d "$storage_root/$dataset" \
        -x "$export_root/images/$dataset/predicted_obtained/"  &
    "$script_dir"/img_make/behavior_plot.py -d "$storage_root/$dataset" \
        -x "$export_root/images/$dataset/behavior/"  &
    "$script_dir"/img_make/box_performance_plot.py -d "$storage_root/$dataset" \
        -x "$export_root/images/$dataset/box/"  &
    "$script_dir"/img_make/bar_ratio_plot.py -d "$storage_root/$dataset" \
        -x "$export_root/images/$dataset/bar/"  &
    "$script_dir"/img_make/convergence_plot.py -d "$storage_root/$dataset" \
        -x "$export_root/images/$dataset/convergence/" &
    "$script_dir"/img_make/time_plot.py -d "$storage_root/$dataset" \
        -x "$export_root/images/$dataset/timing/" &
    wait
done

set +uexo
