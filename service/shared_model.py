import pandas as pd
from datetime import date
from abc import ABC
from sklearn.metrics import recall_score, precision_score

from repository.bigquery import Monitor


class SharedModel(ABC):
    Task: str = None
    Model: str = None
    Days: int = None

    def __init__(self):
        self._bigquery = None

    @property
    def bigquery(self):
        if self._bigquery is None:
            self._bigquery = Monitor()
        return self._bigquery

    def evaluate(self, data_date: date, label_df: pd.DataFrame):
        recall = recall_score(label_df['actual_label'], label_df['predict_label'], average='binary')
        precision = precision_score(label_df['actual_label'], label_df['predict_label'], average='binary')

        general_message = f'會員{self.Model}模型 {data_date} 驗證結果\n' \
                          f'precision: {precision}\n' \
                          f'recall: {recall}'

        self._send_general_message(general_message)

        precision_list = []
        for index, hall_df in label_df.groupby(["hall_id"]):
            hall_id, = index

            y_pred = hall_df['predict_label']
            y_true = hall_df['actual_label']
            precision = precision_score(y_true, y_pred)
            if precision < 0.7:
                precision_list.append(hall_id)

        error_hall_len = len(precision_list)
        if error_hall_len > 0:
            error_label_df = label_df[label_df["hall_id"].isin(precision_list)]
            y_pred = error_label_df['predict_label']
            y_true = error_label_df['actual_label']
            error_precision = precision_score(y_true, y_pred)
            error_recall = recall_score(y_true, y_pred)

            error_message = f'會員{self.Model}模型 {data_date}\n' \
                            f'precision 小於0.7的廳有 {error_hall_len} 個\n' \
                            f'平均precision: {error_precision}\n' \
                            f'平均recall: {error_recall}'
            self._send_error_message(error_message)

    def _send_general_message(self, message: str) -> None:
        pass

    def _send_error_message(self, message: str) -> None:
        pass
