from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.styles import Border
from openpyxl.styles import Side
from openpyxl.styles import PatternFill
from openpyxl.styles import Alignment


def create_excel(items, output_file):
    wb = Workbook()
    ws = wb.active

    ws.title = "Товары"

    headers = [
        "№",
        "Наименование",
        "Характеристики",
        "Кол-во",
        "Цена с НДС",
        "Общая сумма с НДС",
        "Фото"
    ]

    header_fill = PatternFill(
        fill_type="solid",
        start_color="D9D9D9",
        end_color="D9D9D9"
    )

    bold_font = Font(
        bold=True,
        name="Times New Roman",
        size=12
    )

    normal_font = Font(
        name="Times New Roman",
        size=12
    )

    thin = Side(style="thin")

    border = Border(
        left=thin,
        right=thin,
        top=thin,
        bottom=thin
    )

    center = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True
    )

    left = Alignment(
        horizontal="left",
        vertical="top",
        wrap_text=True
    )

    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = bold_font
        cell.fill = header_fill
        cell.border = border
        cell.alignment = center

    row = 2

    for item in items:

            ws.cell(row=row, column=1).value = item.get("number", "")
            ws.cell(row=row, column=2).value = item.get("name", "")
            ws.cell(row=row, column=3).value = item.get("characteristics", "")

            quantity = item.get("quantity", "1")

            try:
                quantity = int(quantity)
            except:
                quantity = 1

            ws.cell(row=row, column=4).value = quantity

            # Цена пустая
            ws.cell(row=row, column=5).value = ""

            # Формула суммы
            ws.cell(row=row, column=6).value = f"=D{row}*E{row}"
            # Фото пустое
            ws.cell(row=row, column=7).value = ""

            for c in range(1, 8):

                cell = ws.cell(row=row, column=c)

                cell.font = normal_font
                cell.border = border

                if c == 3:
                    cell.alignment = left
                else:
                    cell.alignment = center

            row += 1

    total_row = row + 2

    ws.cell(row=total_row, column=5).value = "ИТОГО"
    ws.cell(row=total_row, column=5).font = bold_font

    ws.cell(row=total_row, column=6).value = f"=SUM(F2:F{row})"
    ws.cell(row=total_row, column=6).font = bold_font

    widths = {
        "A": 10,
        "B": 35,
        "C": 70,
        "D": 12,
        "E": 18,
        "F": 20,
        "G": 15
    }

    for column, width in widths.items():
        ws.column_dimensions[column].width = width

    wb.save(output_file)