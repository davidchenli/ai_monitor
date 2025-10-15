from datetime import datetime
from google.cloud import logging
from enum import Enum

from config import config


class LogType(Enum):
    ERROR_LOG = "error"
    AUDIT_LOG = "audit"


class Client:
    SERVICE_NAME = "ai-tag-monitor"

    def __init__(self):
        self.__connection = logging.Client(project=config.bigquery_data_project)

    def send_audit_log(self, result: str, execute_detail: str, request_parameters: dict, env: str):
        log_type = LogType.AUDIT_LOG
        logger = self.__connection.logger(self.SERVICE_NAME)
        logger.log_struct(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "env": env,
                "log": {
                    "result": result,
                    "execute_detail": execute_detail,
                    "parameters": request_parameters
                },
            },
            severity="INFO",
            labels={"service": self.SERVICE_NAME, "log_type": log_type.value}
        )
        print("Wrote Audit logs to {}.".format(logger.name))

    def send_error_log(self, error_detail: str, request_parameters: dict, env: str):
        log_type = LogType.ERROR_LOG
        logger = self.__connection.logger(self.SERVICE_NAME)
        logger.log_struct(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "env": env,
                "log": {
                    "error_detail": error_detail,
                    "parameters": request_parameters
                }
            },
            severity="ERROR",
            labels={"service": self.SERVICE_NAME, "log_type": log_type.value}
        )
        print("Wrote Error logs to {}.".format(logger.name))
