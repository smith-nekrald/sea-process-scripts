import pandas as pd
import xlsxwriter


def pandas2xlsx_transposed(df, workbook, heading=None, lvl=1):
    worksheet = workbook.add_worksheet()

    std_format = workbook.add_format()

    red_format = workbook.add_format()
    red_format.set_bg_color('red')

    blue_format = workbook.add_format()
    blue_format.set_bg_color('blue')

    green_format = workbook.add_format()
    green_format.set_bg_color('green')


    for j in range(df.shape[-1]):
        worksheet.write(j, 0, df.columns[j])

    for i in range(df.shape[0]):
        for j in range(df.shape[-1]):
            value = df.values[i, j]
            fmt = std_format
            if value == 'Pricing':
                fmt = green_format
            elif value == 'Cutoff':
                fmt = blue_format
            elif value == 'Arrival':
                fmt = red_format

            worksheet.write(j, i + 1, str(df.values[i, j]), fmt)

