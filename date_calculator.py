from datetime import datetime, date, time
import numpy as np


class DateCalculator:

    def __init__(self):
        self.now = datetime.now()

    def get_date(self, string=False) -> date | str:
        if self.now.hour < 5:  # between 0am and 5am
            return self._get_yesterday()
        d = self.now.date()
        if string:
            return str(d)
        return d

    def _get_yesterday(self) -> str:
        # TODO: currently not working
        yesterday = np.subtract(
            np.datetime64(self.now.date()),
            np.timedelta64(1, "D"),
            casting="unsafe"
        )
        month = str(yesterday).split("-")[1].replace("0", "")
        day = str(yesterday).split("-")[2].replace("0", "")
        correct_date = day + "/" + month
        return correct_date

    def get_time(self, string=False) -> time | str:
        t = self.now.time().replace(microsecond=0)
        if string:
            return str(t)
        return t

    def get_past_date(self, quantity: int, unit: str):
        day = np.subtract(
            np.datetime64(self.now.date()),
            np.timedelta64(quantity, unit),
            casting="unsafe"
        )
        day = datetime.strptime(str(day), "%Y-%m-%d")
        return day.date()

    @staticmethod
    def format_to_str(datetime_obj, format: str) -> str:
        return datetime.strftime(datetime_obj, format)