import os
from datetime import datetime
from openpyxl import Workbook, load_workbook

FILE_NAME = "appointments.xlsx"


def init_file():
    if not os.path.exists(FILE_NAME):
        wb = Workbook()

        ws_schedule = wb.active
        ws_schedule.title = "Schedule"
        ws_schedule.append(["Дата", "Время"])

        ws_appointments = wb.create_sheet("Appointments")
        ws_appointments.append([
            "Дата", "Время", "Имя", "Телефон",
            "Telegram аккаунт", "Дата создания"
        ])

        wb.save(FILE_NAME)


# ---------- РАСПИСАНИЕ ----------

from datetime import datetime
from openpyxl import load_workbook

def get_available_dates():
    wb = load_workbook(FILE_NAME)
    ws = wb["Schedule"]

    dates = []

    for row in ws.iter_rows(min_row=2, values_only=True):
        cell = row[0]

        if isinstance(cell, datetime):
            dates.append(cell.strftime("%d.%m"))
        elif isinstance(cell, str) and cell.strip():
            dates.append(cell.strip())

    return sorted(set(dates))


def get_available_times(selected_date):
    wb = load_workbook(FILE_NAME)
    ws_schedule = wb["Schedule"]
    ws_appointments = wb["Appointments"]

    scheduled_times = []

    for row in ws_schedule.iter_rows(min_row=2, values_only=True):
        date_cell, times_cell = row

        if isinstance(date_cell, datetime):
            date_str = date_cell.strftime("%d.%m")
        else:
            date_str = str(date_cell).strip()

        if date_str == selected_date:
            times = str(times_cell).split(",")
            for t in times:
                scheduled_times.append(t.strip())

    booked = [
        (r[0], r[1])
        for r in ws_appointments.iter_rows(min_row=2, values_only=True)
    ]

    return [
        time
        for time in scheduled_times
        if (selected_date, time) not in booked
    ]


# ---------- ЗАПИСИ ----------

def add_appointment(date, time, name, phone, username):
    wb = load_workbook(FILE_NAME)
    ws = wb["Appointments"]

    ws.append([
        date,
        time,
        name,
        phone,
        username,
        datetime.now().strftime("%d.%m.%Y %H:%M")
    ])

    wb.save(FILE_NAME)


def get_user_appointments(username):
    wb = load_workbook(FILE_NAME)
    ws = wb["Appointments"]

    return [
        row for row in ws.iter_rows(min_row=2, values_only=True)
        if row[4] == username
    ]


def delete_appointment(username, date, time):
    wb = load_workbook(FILE_NAME)
    ws = wb["Appointments"]

    for i in range(2, ws.max_row + 1):
        if (
            ws.cell(i, 1).value == date and
            ws.cell(i, 2).value == time and
            ws.cell(i, 5).value == username
        ):
            ws.delete_rows(i)
            wb.save(FILE_NAME)
            return True

    return False

def storage_exists():
    return os.path.exists(FILE_NAME)
