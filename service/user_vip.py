from datetime import date, timedelta

import decorators
from repository.Enums import UserTagTask, UserTagThreshold
from .shared_model import SharedModel


class UserVIPMonitor(SharedModel):
    Task = UserTagTask.UserVIP
    Model = "潛在VIP客"
    Days = 29

    def __init__(self):
        super().__init__()

    @decorators.timer
    def execute(self, data_date: date, hall_id: int) -> None:
        start_date = data_date - timedelta(days=self.Days)
        end_date = data_date

        evaluate_user_df = self.bigquery.get_evaluate_target_user(start_date, hall_id)
        actual_vip_label_df = self.bigquery.get_user_vip_real_label(start_date, end_date, hall_id)
        predict_vip_label_df = self.bigquery.get_past_predict_result_by_task(self.Task.value, start_date, hall_id)

        threshold = UserTagThreshold[self.Task]
        predict_vip_label_df["predict_label"] = predict_vip_label_df["predict_value"] > threshold
        predict_vip_label_df["predict_label"] = predict_vip_label_df["predict_label"].astype(int)

        merge_cols = ["hall_id", "user_id", "lobby_group"]
        label_df = evaluate_user_df.merge(actual_vip_label_df, on=merge_cols, how="left").merge(predict_vip_label_df,
                                                                                                on=merge_cols,
                                                                                                how="left")
        label_df[["vip_class", "predict_label"]] = label_df[["vip_class", "predict_label"]].fillna(0)
        label_df = label_df.rename(columns={"vip_class": "actual_label"})

        if label_df.empty:
            return

        self.evaluate(data_date, label_df)
