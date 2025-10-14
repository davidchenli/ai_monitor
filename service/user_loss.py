from datetime import date, timedelta

import decorators
from repository.Enums import UserTagTask, UserTagThreshold
from .shared_model import SharedModel


class UserLossMonitor(SharedModel):
    Task = UserTagTask.UserLoss
    Model = "即將流失客"
    Days = 6

    def __init__(self):
        super().__init__()

    @decorators.timer
    def execute(self, data_date: date, hall_id: int) -> None:
        end_date = data_date - timedelta(days=self.Days)

        evaluate_user_df = self.bigquery.get_active_user(end_date, hall_id)
        predict_df = self.bigquery.get_past_predict_result_by_task(self.Task.value, end_date, hall_id).drop(
            columns=["lobby_group"])
        actual_df = self.bigquery.get_user_loss_real_label(end_date, hall_id)

        threshold = UserTagThreshold[self.Task]
        predict_df["predict_label"] = predict_df["predict_value"] > threshold
        predict_df["predict_label"] = predict_df["predict_label"].astype(int)

        merge_cols = ["hall_id", "user_id"]
        label_df = evaluate_user_df.merge(predict_df, on=merge_cols, how="left").merge(actual_df, on=merge_cols,
                                                                                       how="left")
        label_df[["loss_class", "predict_value"]] = label_df[["loss_class", "predict_label"]].fillna(0)

        label_df = label_df.rename(columns={"loss_class": "actual_label"})

        if label_df.empty:
            return

        self.evaluate(data_date, label_df)
