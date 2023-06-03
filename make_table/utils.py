from typing import Optional
from typing import Any
from typing import List

import pandas as pd
import docx


def pandas2docx(df: pd.DataFrame, doc: docx.Document,
                heading: Optional[str] = None, lvl: int = 1) -> None:
    if heading is not None:
        doc.add_heading(heading, level=lvl)
    tbl: Any = doc.add_table(df.shape[0] + 1, df.shape[1])
    ind: int; jdx: int
    for jdx in range(df.shape[-1]):
        tbl.cell(0, jdx).text = df.columns[jdx]
    for ind in range(df.shape[0]):
        for jdx in range(df.shape[-1]):
            tbl.cell(ind + 1, jdx).text = str(df.values[ind, jdx])


def rename_algo(algo: str) -> str:
    algo = algo.replace("StrategicAlgorithm:<", "")
    algo = algo.replace(">", "")
    algo = algo.replace("det_cut_plane", "dcp")
    algo = algo.replace("_spot", "")
    algo = algo.replace("_allotment", "")
    algo = algo.replace("benders", "brs")
    return algo


def make_dataset_title(folder_name: str) -> str:
    if "/" in folder_name or "\\" in folder_name:
        raise ValueError("Wrong folder name format!")
    if folder_name.startswith("data_"):
        folder_name = folder_name.replace("data_", "")
    tokens: List[str] = folder_name.strip().split("_")
    set_type: str = tokens[0].capitalize()
    port_cnt: str = tokens[2]
    vessel_cnt: str = tokens[4]
    demand_type: str = tokens[-2].capitalize()
    result_template: str = "{}-P{}-V{}-{}"
    return result_template.format(set_type, port_cnt, vessel_cnt, demand_type)

