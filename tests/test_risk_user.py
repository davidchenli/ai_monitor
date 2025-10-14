import pandas as pd
from datetime import date, timedelta
from unittest.mock import Mock
from pytest_mock import MockerFixture

from repository.bigquery import Monitor
from service.risk_user import RiskUserMonitor
from service.shared_model import SharedModel


def test_risk_user(mock_date: date, mock_monitor_bigquery: Mock, mocker: MockerFixture):
    past_predict_df = pd.DataFrame({
        'hall_id': [1, 1, 1, 1],
        'user_id': [1, 2, 3, 4],
        'data_date': [mock_date - timedelta(days=20), mock_date - timedelta(days=20), mock_date - timedelta(days=1),
                      mock_date - timedelta(days=1)],
        'predict_value': [1, 1, 1, 1]})

    feature_df = pd.DataFrame({
        'hall_id': [1, 1, 1, 1],
        'user_id': [1, 2, 3, 4],
        'data_date': [mock_date - timedelta(days=20), mock_date - timedelta(days=20), mock_date - timedelta(days=1),
                      mock_date - timedelta(days=1)],
        'recent_actual_count': [0.2, 0.3, 0.4, 0.5],
        'recent_lobby_count': [0.4, 0.5, 8, 9],
        'bet_ratio': [0.01, 0.02, 4, 5],
        'payoff_ratio': [0.2, 0.3, 2, 4],
        'withdraw_ratio': [0.1, 0.2, 1, 4],
        'premium_ratio': [0.03, 0.01, 2, 3],
        'win_ratio': [0.5, 0.3, 0.5, 1.5],
        'bit_wagers_ratio': [0.2, 0.3, 0.2, 1.2],
        'bit_valid_ratio': [0.1, 0.2, 0.1, 0.2],
        'bit_payoff_ratio': [0.2, 0.3, 0.2, 1.2]})

    mock_general_message = mocker.patch.object(SharedModel, attribute='_send_general_message',
                                               return_value=None)

    mock_error_message = mocker.patch.object(SharedModel, attribute='_send_error_message',
                                             return_value=None)

    mocker.patch.object(Monitor, attribute='get_past_predict_result_by_range', return_value=past_predict_df)
    mocker.patch.object(Monitor, attribute='get_risk_user_feature', return_value=feature_df)

    monitor = RiskUserMonitor()
    monitor.execute(mock_date, 1)

    general_message = mock_general_message.call_args[0][0]
    assert general_message == '會員行為異常模型 2024-04-22 驗證結果\n' \
                              'offset: 2.92'

    error_message = mock_error_message.call_args[0][0]
    assert error_message == '會員行為異常模型 2024-04-22\n' \
                            'offset 大於 1 的廳有 1 個\n' \
                            '平均offset: 2.92'
