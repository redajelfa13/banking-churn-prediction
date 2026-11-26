from abc import ABC, abstractmethod
import pandas as pd


class BaseExporter(ABC):
    """
    Base class for all exporters.
    Converts simulation objects → structured tables ready for SQL.
    """

    def __init__(self, data):
        self.data = data

    @abstractmethod
    def transform(self):
        """
        Must be implemented by all child exporters.
        Should return: list[dict]
        """
        pass

    def to_dataframe(self):
        return pd.DataFrame(self.transform())

    def to_csv(self, path: str):
        df = self.to_dataframe()
        df.to_csv(path, index=False)

    def to_dict(self):
        return self.transform()