import pandas as pd

from config import config
from submodule.bigquery import bigquery_gbq


class Client:
    _CREDENTIAL = None

    _DATA_PROJECT = config.bigquery_data_project

    _OUTPUT_DATASET = config.bigquery_ai_output_dataset

    _RISK_USER_FEATURE_VIEW = 'ai_risk_user_data_view'
    _USER_LOYALTY_LOBBY_GROUP_BET_VIEW = 'ai_user_loyalty_lobby_group_bet_data_view'
    _USER_LOYALTY_ACTIVE_VIEW = 'ai_user_loyalty_active_data_view'
    _USER_LOSS_LABEL_VIEW = 'ai_user_loss_label_view'
    _USER_LOYALTY_LABEL_VIEW = 'ai_user_loyalty_label_view'
    _MODEL_RESULT_VIEW = 'ai_model_predict_data_view'

    def __init__(self):
        self._client = bigquery_gbq.Client(self._DATA_PROJECT, self._CREDENTIAL)

    @property
    def output_dataset(self) -> str:
        return f'{self._DATA_PROJECT}.{self._OUTPUT_DATASET}'

    @property
    def risk_user_feature_view(self) -> str:
        return f'{self.output_dataset}.{self._RISK_USER_FEATURE_VIEW}'

    @property
    def user_loyalty_lobby_group_bet_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_LOBBY_GROUP_BET_VIEW}'

    @property
    def user_loyalty_active_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_ACTIVE_VIEW}'

    @property
    def user_loss_label_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOSS_LABEL_VIEW}'

    @property
    def user_loyalty_label_view(self) -> str:
        return f'{self.output_dataset}.{self._USER_LOYALTY_LABEL_VIEW}'

    @property
    def model_monitor_view(self) -> str:
        return f'{self.output_dataset}.{self._MODEL_RESULT_VIEW}'

    def get(self, query: str) -> pd.DataFrame:
        return self._client.get(query)
