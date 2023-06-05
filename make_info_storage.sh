#!/usr/bin/env bash

# Bash script to parse and collect information from launch directory into storage.
# Also exports summaries and tables into LaTeX and Microsoft Word.

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

set -uexo pipefail

script_path=`readlink -f "${BASH_SOURCE[0]}"`
script_dir=`dirname "$script_path"`

code_root=`readlink -f "$script_dir"/..`
experiment_root="${code_root}/experiment"
presets_root="$code_root"/presets
export_root="${experiment_root}/export"
finished_logdir_path="${experiment_root}/finished_logdirs/"

storage_root="$experiment_root/storage"
mkdir -p "${storage_root}"

suffix="ufgm"

source "$presets_root"/data_lists.sh
declare dataset_list

items=( "${dataset_list[@]}" )

for set_name in "${items[@]}"; do
    if [ -d "$finished_logdir_path/$set_name" ]; then
       "$script_dir"/add_input_info.py -d "$finished_logdir_path/$set_name" -s "$storage_root" 
       "$script_dir"/add_algo_info.py -d "$finished_logdir_path/$set_name" \
          -s $storage_root --suffix "$suffix"
       "$script_dir"/add_eval_graphs_info.py -d "$finished_logdir_path/$set_name" \
          -s "$storage_root" --suffix "$suffix"
    fi
done

formats=(tex docx)

for fmt in "${formats[@]}"; do
    mkdir -p "$export_root/$fmt"
    tex_str="tex"

    if [ "$fmt" == "$tex_str" ]; then
        mkdir -p "$export_root/$fmt/raw"
        "$script_dir"/make_table/export_compare.py -s "$storage_root" \
            -x "$export_root/$fmt/raw/compare.$fmt"  --format "$fmt"
        "$script_dir"/make_table/export_info.py -s "$storage_root" \
            -x "$export_root/$fmt/raw/info.$fmt"  --format "$fmt"
        "$script_dir"/make_table/export_perform_long.py -s "$storage_root" \
            -x "$export_root/$fmt/raw/long.$fmt"  --format "$fmt"
        "$script_dir"/make_table/export_perform_short.py -s "$storage_root" \
            -x "$export_root/$fmt/raw/short.$fmt"  --format "$fmt"
        "$script_dir"/make_table/export_set_table.py -s "$storage_root" \
            -x "$export_root/$fmt/raw/set.$fmt" --format "$fmt"
    fi
    
    "$script_dir"/make_table/export_compare.py -s "$storage_root" \
        -x "$export_root/$fmt/compare.$fmt" -a --format "$fmt"
    "$script_dir"/make_table/export_info.py -s "$storage_root" \
        -x "$export_root/$fmt/info.$fmt" -a --format "$fmt"
    "$script_dir"/make_table/export_perform_long.py -s "$storage_root" \
        -x "$export_root/$fmt/long.$fmt" -a --format "$fmt"
    "$script_dir"/make_table/export_perform_short.py -s "$storage_root" \
        -x "$export_root/$fmt/short.$fmt" -a --format "$fmt"
    "$script_dir"/make_table/export_set_table.py -s "$storage_root" \
        -x "$export_root/$fmt/set.$fmt" -a --format "$fmt"

    for set_name in "${items[@]}"; do
        if [ -d "$finished_logdir_path/$set_name" ]; then
            mkdir -p "$export_root/$fmt/"{compare,info,long,short}"/$set_name/"
            "$script_dir"/make_table/export_compare.py -s "$storage_root" \
                -x "$export_root/$fmt/compare/$set_name/compare.$fmt" \
                --only "$set_name" --format "$fmt"
            "$script_dir"/make_table/export_info.py -s "$storage_root" \
                -x "$export_root/$fmt/info/$set_name/info.$fmt" --only "$set_name" --format "$fmt"
            "$script_dir"/make_table/export_perform_long.py -s "$storage_root" \
                -x "$export_root/$fmt/long/$set_name/long.$fmt" --only "$set_name" --format "$fmt"
            "$script_dir"/make_table/export_perform_short.py -s "$storage_root" \
                -x "$export_root/$fmt/short/$set_name/short.$fmt" \
                --only "$set_name" --format "$fmt"
        fi
    done

done

