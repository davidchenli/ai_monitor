import pandas as pd
from datetime import date
from unittest.mock import Mock
from pytest_mock import MockerFixture

from repository.bigquery import Monitor
from service.user_health import UserHealthMonitor
from service.shared_model import SharedModel


def test_health(mock_date: date, mock_monitor_bigquery: Mock, mocker: MockerFixture):
    active_user_df = pd.DataFrame({
        'hall_id': [1, 1, 1, 1],
        'user_id': [1, 2, 3, 4],
        'lobby_group': [1, 1, 1, 1]})

    user_health_real_label = pd.DataFrame({
        'hall_id': [1, 1, 1, 1],
        'user_id': [1, 2, 3, 4],
        'lobby_group': [1, 1, 1, 1],
        'heal_class': [0, 0, 1, 1]})

    past_predict_result = pd.DataFrame({
        'hall_id': [1, 1, 1, 1],
        'user_id': [1, 2, 3, 4],
        'lobby_group': [1, 1, 1, 1],
        'predict_value': [1, 1, 0, 0]})

    mock_general_message = mocker.patch.object(SharedModel, attribute='_send_general_message',
                                               return_value=None)

    mock_error_message = mocker.patch.object(SharedModel, attribute='_send_error_message',
                                             return_value=None)

    mocker.patch.object(Monitor, attribute='get_evaluate_target_user', return_value=active_user_df)
    mocker.patch.object(Monitor, attribute='get_user_health_real_label', return_value=user_health_real_label)
    mocker.patch.object(Monitor, attribute='get_past_predict_result_by_task', return_value=past_predict_result)

    monitor = UserHealthMonitor()
    monitor.execute(mock_date, 1)

    general_message = mock_general_message.call_args[0][0]
    assert general_message == '會員小額健康客模型 2024-04-22 驗證結果\n' \
                              'precision: 0.0\n' \
                              'recall: 0.0'

    error_message = mock_error_message.call_args[0][0]
    assert error_message == '會員小額健康客模型 2024-04-22\n' \
                            'precision 小於0.7的廳有 1 個\n' \
                            '平均precision: 0.0\n' \
                            '平均recall: 0.0'
