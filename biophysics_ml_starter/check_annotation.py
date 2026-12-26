from openpyxl import load_workbook
from src.config import EXPERT_ANNOTATION_PATH

wb = load_workbook(EXPERT_ANNOTATION_PATH, read_only=True)
ws = wb["Разметка"]

print("Список тематик:\n")

for row in ws.iter_rows(min_row=2, values_only=True):
    print(row[0], "|", row[1])

wb.close()