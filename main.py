import logging
import argparse
import traceback
from typing import Dict, Any
from datetime import datetime, timedelta

from config import config
from repository import cloud_logging
from service import UserLossMonitor, UserVIPMonitor, UserHealthMonitor, RiskUserMonitor


def parse_arguments() -> Dict[str, Any]:
    current_datetime = datetime.now(config.current_timezone)
    data_date = (current_datetime - timedelta(days=1)).date()

    parser = argparse.ArgumentParser(add_help=False)

    parser.add_argument('-d', '--date', type=lambda s: datetime.strptime(s, "%Y-%m-%d").date(), help='data_date',
                        default=data_date)
    parser.add_argument('-h', '--hall_id', type=str, help='hall_id')
    parser.add_argument('-t', '--task', type=str, help='task')

    args = parser.parse_args()

    return {
        "data_date": args.date,
        "hall_id": args.hall_id,
        "task": args.task,
    }


def get_execute_task(task):
    try:
        task_map = {
            'user_loss': UserLossMonitor,  # 即將流失客
            'user_vip': UserVIPMonitor,  # 潛在vip客
            'user_health': UserHealthMonitor,  # 小額健康客
            'risk_user': RiskUserMonitor  # 壞壞客
        }
        task_function = task_map[task]
        return task_function()
    except:
        raise ValueError(f"Cannot get required task {task}!")


def main():
    result = None
    data_date = None
    hall_id = None
    task = None

    cloud_logger = cloud_logging.Client()
    try:
        arg_dict = parse_arguments()
        data_date = arg_dict.get("data_date")
        hall_id = arg_dict.get("hall_id")
        task = arg_dict.get("task")

        if task is None:
            raise KeyError("required task")

        logging.info(f"input params hall = {hall_id}, task = {task},data_date = {data_date}")

        execute_task = get_execute_task(task)
        execute_task.execute(data_date, hall_id)
        result = "Success"

    except Exception:
        result = "Failure"
        logging.exception(traceback.format_exc())
        raise

    finally:
        message = f"Execution of {task} completed, result is {result}"
        logging.info(message)
        request_parameter = {
            "data_date": str(data_date),
            "hall_id": hall_id,
            "task": task
        }
        cloud_logger.send_audit_log(result=result, execute_detail=message, request_parameters=request_parameter,
                                    env=config.env.value)
        if result == "Failure":
            cloud_logger.send_error_log(error_detail=traceback.format_exc(), request_parameters=request_parameter,
                                        env=config.env.value)


if __name__ == '__main__':
    main()
