import pandas as pd
from datetime import date, timedelta

import decorators
from repository.Enums import UserTagTask, RiskUserTagThreshold
from .shared_model import SharedModel


class RiskUserMonitor(SharedModel):
    Task = UserTagTask.RiskUser
    Model = "行為異常"
    Days = 29

    def __init__(self):
        super().__init__()

    @decorators.timer
    def execute(self, data_date: date, hall_id: int) -> None:
        start_date = data_date - timedelta(days=self.Days)
        end_date = data_date - timedelta(days=1)
        predict_df = self.bigquery.get_past_predict_result_by_range(self.Task.value, start_date, end_date, hall_id)

        threshold = RiskUserTagThreshold[self.Task]
        real_risk_user_df = predict_df[predict_df["predict_value"] > threshold].drop(columns=["predict_value"])
        hall_user_list = [(a, b) for a, b in zip(real_risk_user_df['hall_id'], real_risk_user_df['user_id'])]
        risk_user_feature_df = self.bigquery.get_risk_user_feature(start_date, end_date, hall_user_list)

        common_cols = ["hall_id", "user_id", "data_date"]
        user_df = real_risk_user_df.merge(risk_user_feature_df, on=common_cols)
        past_user_df = user_df[user_df["data_date"] < end_date].copy()
        today_user_df = user_df[user_df["data_date"] == end_date].copy()

        monitor_columns = ['recent_actual_count', 'recent_lobby_count', 'bet_ratio', 'payoff_ratio', 'withdraw_ratio',
                           'premium_ratio', 'win_ratio', 'bit_wagers_ratio', 'bit_valid_ratio', 'bit_payoff_ratio']

        today_df_describe_df = today_user_df[monitor_columns].describe()
        past_df_describe_df = past_user_df[monitor_columns].describe()

        offset = self.calculate_offset(today_df_describe_df, past_df_describe_df)

        general_message = f'會員{self.Model}模型 {data_date} 驗證結果\n' \
                          f'offset: {offset}'

        self._send_general_message(general_message)

        offset_list = []
        for index, hall_today_user_df in today_user_df.groupby(["hall_id"]):
            hall_id, = index
            hall_today_df_describe_df = hall_today_user_df[monitor_columns].describe()
            hall_offset = self.calculate_offset(hall_today_df_describe_df, past_df_describe_df)
            if hall_offset > 1:
                offset_list.append(hall_id)

        error_hall_len = len(offset_list)
        if error_hall_len > 0:
            error_hall_today_df = today_user_df[today_user_df["hall_id"].isin(offset_list)]
            error_hall_today_df_describe_df = error_hall_today_df[monitor_columns].describe()
            error_offset = self.calculate_offset(error_hall_today_df_describe_df, past_df_describe_df)

            error_message = f'會員{self.Model}模型 {data_date}\n' \
                            f'offset 大於 1 的廳有 {error_hall_len} 個\n' \
                            f'平均offset: {error_offset}'
            self._send_error_message(error_message)

    @staticmethod
    def calculate_offset(past_df_describe_df: pd.DataFrame, today_df_describe_df: pd.DataFrame) -> float:

        today_df_describe = today_df_describe_df.loc[['25%', '75%']]
        past_df_describe = past_df_describe_df.loc[['25%', '75%']]
        std_past = past_df_describe_df.loc[["std"]].T

        raw_offset = abs(today_df_describe - past_df_describe).T
        raw_offset = raw_offset.merge(std_past, left_index=True, right_index=True)
        raw_offset = raw_offset[raw_offset["std"] > 0]

        raw_offset['25%'] = raw_offset['25%'] / raw_offset["std"]
        raw_offset['75%'] = raw_offset['75%'] / raw_offset["std"]
        offset = raw_offset[['25%', '75%']].mean(axis=0).mean()
        return round(offset, 2)
