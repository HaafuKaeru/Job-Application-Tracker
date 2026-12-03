from datetime import datetime
import numpy as np


class DateCalculator:
    """
    Class to figure out the date
    """
    def __init__(self):
        self.now = datetime.now()

    def get_date(self) -> datetime:
        if self.now.hour < 5:  # before 5am
            return self._get_yesterday()
        date = self.now.date()
        return datetime.strptime(str(date), "%Y-%m-%d")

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