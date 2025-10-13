import pandas as pd
from datetime import date

from .client import Client


class Monitor(Client):

    def __init__(self):
        super().__init__()

    def get_past_predict_result_by_task(self, task: str, data_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f"""
            SELECT
                hall_id, 
                user_id,
                lobby_group,
                predict_value 
            FROM {self.model_monitor_view}
            WHERE {hall_condition} 
                AND task = '{task}' 
                AND data_date = '{data_date}' """
        return self.get(query)

    def get_active_user(self, data_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f"""
            SELECT
                hall_id, 
                user_id 
            FROM {self.user_loyalty_active_view}
            WHERE {hall_condition} 
                AND data_date = '{data_date}' """
        return self.get(query)

    def get_user_loss_real_label(self, data_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f"""
            SELECT
                hall_id, 
                user_id,
                loss_class 
            FROM {self.user_loss_label_view}
            WHERE {hall_condition} 
                AND data_date = '{data_date}' """
        return self.get(query)

    def get_user_vip_real_label(self, start_date: date, end_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f'''
            SELECT DISTINCT
                hall_id, 
                user_id, 
                lobby_group, 
                vip_class
            FROM {self.user_loyalty_label_view}
            WHERE data_date BETWEEN '{start_date}' AND '{end_date}' 
                 AND vip_class = 1 
                 AND {hall_condition}'''
        return self.get(query)

    def get_user_health_real_label(self, start_date: date, end_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f'''
            SELECT DISTINCT
                hall_id, 
                user_id, 
                lobby_group,  
                heal_class
            FROM {self.user_loyalty_label_view}
            WHERE data_date BETWEEN '{start_date}' AND '{end_date}' 
                AND heal_class = 1 
                AND {hall_condition} '''
        return self.get(query)

    def get_evaluate_target_user(self, data_date: date, hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f'''
        SELECT  
            hall_id, 
            user_id, 
            lobby_group
        FROM {self.user_loyalty_lobby_group_bet_view}
        WHERE data_date = '{data_date}'  
            AND {hall_condition}'''
        return self.get(query)

    def get_past_predict_result_by_range(self, task: str, start_date: date, end_date: date,
                                         hall_id: int) -> pd.DataFrame:
        hall_condition = f'hall_id = {hall_id}' if pd.notnull(hall_id) else f'True'
        query = f"""
            SELECT
                hall_id, 
                user_id,
                data_date,
                predict_value 
            FROM {self.model_monitor_view}
            WHERE {hall_condition} 
                AND task = '{task}' 
                AND data_date BETWEEN "{start_date}" AND "{end_date}" """
        return self.get(query)

    def get_risk_user_feature(self, start_date: date, end_date: date, hall_user_list: list) -> pd.DataFrame:
        hall_user_string = ','.join([f'''({hall_id}, {user_id})''' for hall_id, user_id in hall_user_list])
        query = f''' SELECT
                hall_id, 
                user_id, 
                data_date, 
                IFNULL(CASE WHEN recent_actual_count>1 THEN 1 ELSE recent_actual_count END, 0) AS recent_actual_count, 
                IFNULL(recent_lobby_count, 0) AS recent_lobby_count,
                IFNULL(bet_ratio, 0) AS bet_ratio,
                IFNULL(CASE WHEN payoff_ratio>1 THEN 1 WHEN payoff_ratio<-1 THEN -1 ELSE payoff_ratio END, 0) AS payoff_ratio,
                IFNULL(CASE WHEN withdraw_ratio>1 or withdraw_ratio<0 THEN 1 ELSE withdraw_ratio END, 0) AS withdraw_ratio,
                IFNULL(
                  SAFE_DIVIDE(
                    ((CASE WHEN premium_ratio>0.1 THEN 0.1 ELSE premium_ratio END) - (CASE WHEN max_premium_ratio>0.1 THEN 0.1 ELSE max_premium_ratio END)), 
                    ((CASE WHEN max_premium_ratio>0.1 THEN 0.1 ELSE max_premium_ratio END)-min_premium_ratio)), 0 ) AS premium_ratio,
                IFNULL(win_ratio, 0) AS win_ratio,
                IFNULL(bit_wagers_ratio, 0) AS bit_wagers_ratio,
                IFNULL(bit_valid_ratio, 0) AS bit_valid_ratio,
                IFNULL(CASE WHEN bit_payoff_ratio > 1 THEN 1 WHEN bit_payoff_ratio < -1 THEN -1 ELSE bit_payoff_ratio END, 0) AS bit_payoff_ratio,
            FROM (
                SELECT 
                    hall_id, 
                    user_id, 
                    data_date, 
                    SAFE_DIVIDE(SAFE_DIVIDE(acc_recent_actual_count, acc_actual_div_days), acc_actual_day_count)AS recent_actual_count, 
                    SAFE_DIVIDE(1, SAFE_DIVIDE(acc_recent_lobby_count, acc_actual_day_count))AS recent_lobby_count, 
                    SAFE_DIVIDE(SAFE_DIVIDE(acc_balance_valid_bet, acc_bet_balance), acc_balance_wagers_count)AS bet_ratio, 
                    SAFE_DIVIDE(acc_balance_payoff, acc_balance_valid_bet) AS payoff_ratio, 
                    SAFE_DIVIDE(SAFE_DIVIDE(acc_withdraw_amount, acc_withdraw_balance), acc_withdraw_count)AS withdraw_ratio, 
                    SAFE_DIVIDE(SAFE_DIVIDE(acc_premium_amount, acc_premium_valid_bet), acc_premium_day_count)AS premium_ratio, 
                    MAX(SAFE_DIVIDE(SAFE_DIVIDE(acc_premium_amount, acc_premium_valid_bet), acc_premium_day_count)) OVER (PARTITION BY data_date) AS max_premium_ratio, 
                    MIN(SAFE_DIVIDE(SAFE_DIVIDE(acc_premium_amount, acc_premium_valid_bet), acc_premium_day_count)) OVER (PARTITION BY data_date) AS min_premium_ratio, 
                    SAFE_DIVIDE(acc_wins_count, acc_wagers_count) AS win_ratio, 
                    SAFE_DIVIDE(acc_low_wagers_count, (acc_low_wagers_count+acc_high_wagers_count)) AS bit_wagers_ratio, 
                    SAFE_DIVIDE(acc_low_valid_bet, (acc_low_valid_bet+acc_high_valid_bet)) AS bit_valid_ratio, 
                    SAFE_DIVIDE(acc_low_payoff, (acc_low_payoff+acc_high_payoff)) AS bit_payoff_ratio, 
                FROM {self.risk_user_feature_view}
                WHERE data_date BETWEEN '{start_date}' AND '{end_date}'  
                    AND STRUCT(hall_id, user_id) IN ({hall_user_string}))'''
        return self.get(query)
