from typing import Any

import pandas as pd
import xlsxwriter


def pandas2xlsx_transposed(df: pd.DataFrame, workbook: xlsxwriter.Workbook) -> None:
    worksheet: Any = workbook.add_worksheet()
    std_format: Any = workbook.add_format()

    red_format: Any = workbook.add_format()
    red_format.set_bg_color('red')

    blue_format: Any = workbook.add_format()
    blue_format.set_bg_color('blue')

    green_format: Any = workbook.add_format()
    green_format.set_bg_color('green')

    jdx: int
    for jdx in range(df.shape[-1]):
        worksheet.write(jdx, 0, df.columns[jdx])

    ind: int
    for ind in range(df.shape[0]):
        for jdx in range(df.shape[-1]):
            value: str = df.values[ind, jdx]
            fmt: Any = std_format
            if value == 'Pricing':
                fmt = green_format
            elif value == 'Cutoff':
                fmt = blue_format
            elif value == 'Arrival':
                fmt = red_format
            worksheet.write(jdx, ind + 1, str(df.values[ind, jdx]), fmt)

