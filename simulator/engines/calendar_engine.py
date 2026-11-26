from datetime import date

from simulator.utils.config_loader import load_config


calendar_cfg = load_config("calendar.yaml")
economy_cfg = load_config("economy.yaml")


class CalendarEngine:
    """
    Controls the simulation calendar and exposes
    seasonal information used by other engines.
    """

    def __init__(self):

        self.calendar = calendar_cfg
        self.economy = economy_cfg

    def get_month_multiplier(self, month: int) -> float:
        """
        Returns the seasonal spending multiplier
        for a given month.
        """

        seasonal = self.economy["seasonal_spending_index"]

        month_names = {
            1: "january",
            2: "february",
            3: "march",
            4: "april",
            5: "may",
            6: "june",
            7: "july",
            8: "august",
            9: "september",
            10: "october",
            11: "november",
            12: "december",
        }

        return seasonal[month_names[month]]

    def is_salary_period(self, day: int) -> bool:

        salary = self.calendar["salary_processing"]

        return salary["start_day"] <= day <= salary["end_day"]

    def is_ramadan(self, current_date: date) -> bool:

        for holiday in self.calendar["religious_holidays"]:

            if holiday["name"] == "Ramadan":

                start = date.fromisoformat(holiday["start"])
                end = date.fromisoformat(holiday["end"])

                return start <= current_date <= end

        return False

    def is_public_holiday(self, current_date: date) -> bool:

        for holiday in self.calendar["public_holidays"]:

            holiday_date = date.fromisoformat(holiday["date"])

            if holiday_date == current_date:
                return True

        return False