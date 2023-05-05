import pandas as pd
import docx


def pandas2docx(df, doc, heading=None, lvl=1):
    if heading is not None:
        doc.add_heading(heading, level=lvl)
    tbl = doc.add_table(df.shape[0] + 1, df.shape[1])
    for j in range(df.shape[-1]):
        tbl.cell(0, j).text = df.columns[j]
    for i in range(df.shape[0]):
        for j in range(df.shape[-1]):
            tbl.cell(i + 1,j).text = str(df.values[i, j])


def rename_algo(algo):
    algo = algo.replace("StrategicAlgorithm:<", "")
    algo = algo.replace(">", "")
    algo = algo.replace("det_cut_plane", "dcp")
    algo = algo.replace("_spot", "")
    algo = algo.replace("_allotment", "")
    algo = algo.replace("benders", "brs")
    return algo


def make_dataset_title(folder_name):
    if "/" in folder_name or "\\" in folder_name:
        raise ValueError("Wrong folder name format!")
    set_type, demand_type, port_cnt, vessel_cnt = None, None, None, None
    if folder_name.startswith("data_"):
        folder_name = folder_name.replace("data_", "")
    tokens = folder_name.strip().split("_")
    set_type = tokens[0].capitalize()
    port_cnt = tokens[2]
    vessel_cnt = tokens[4]
    demand_type = tokens[-2].capitalize()
    result_template = "{}-P{}-V{}-{}"
    return result_template.format(
            set_type, port_cnt, vessel_cnt, demand_type)

