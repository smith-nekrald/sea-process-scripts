""" Commonly used methods in for making tables.  """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import Optional
from typing import Any
from typing import List

import pandas as pd
import docx


def pandas2docx(df: pd.DataFrame, doc: docx.Document,
                heading: Optional[str] = None, lvl: int = 1) -> None:
    """ Writes pandas dataframe to a Word document. The result looks
    like a header, and a table from the dataframe afterward.

    Args:
        df: DataFrame to export into a document.
        doc: Word Document to write the frame into.
        heading: The document heading.
        lvl: The header level for the heading.
    """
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
    """ Creates human-readable name from the algorithm string.

    Args:
        algo: Original program-returned algorithm name.

    Returns:
        The created human-readable algorithm name.
    """
    algo = algo.replace("StrategicAlgorithm:<", "")
    algo = algo.replace("Algorithm:<", "")
    algo = algo.replace(">", "")

    algo = algo.replace("ipopt_allotment", "Fluid Allotment")
    algo = algo.replace("ipopt_spot", "Fluid Spot")
    algo = algo.replace("lr_spot_ufgm", "LR Spot")
    algo = algo.replace("lr_spot_upgm", "LR Spot")
    algo = algo.replace("lr_spot_cp", "LR Spot")
    algo = algo.replace("lr_spot", "LR Spot")
    algo = algo.replace("baseline_allotment", "Baseline Allotment")
    algo = algo.replace("baseline_spot", "Baseline Spot")
    algo = algo.replace("benders_allotment", "Benders Allotment")

    algo_tokens: List[str] = algo.split(",")
    algo = "+".join(algo_tokens)
    return algo


def make_dataset_title(folder_name: str) -> str:
    """ Creates human-readable dataset title from dataset folder.

    Args:
        folder_name: The name of the dataset folder (directory with data).

    Returns:
        The human-readable dataset title.
    """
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
    result_title: str = result_template.format(
            set_type, port_cnt, vessel_cnt, demand_type)
    acceleration_form: str = tokens[-1].capitalize()
    if acceleration_form == "Slow":
        result_title += "[Slow]"
    return  result_title

