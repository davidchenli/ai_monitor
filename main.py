import sys
import getopt
import functools
import time
from service import user_loss, risk_user, user_vip, user_health
from datetime import datetime, timedelta
import traceback
from repository.SsrBQAdaptor import SsrBQAdaptor
from repository.CloudLogging import CloudLogging
from submodule.cloudlogging.CloudLogging.Enums import Department, Team, Platform
from repository.BqSql import SharedSql
import warnings

from config import config

warnings.simplefilter(action='ignore')

def work_func(task, arg_dict):
    logging = CloudLogging()
    request_parameters = {'data_date': str(arg_dict["data_date"]), 'task': task, 'hall_name': arg_dict["hall"]}

    print(f'excuse {arg_dict["hall"]} database\n'
          f'daily restore date {arg_dict["data_date"]}\n'
          f'task is {task}')
    logging.collect_audit_log(f'base params: data_date: {request_parameters}')

    task_map = {
        # 分析
        'healthy': functools.partial(HealthyMonitor, arg_dict=arg_dict),  # healthy模型監控
        't40003': functools.partial(T40003Monitor, arg_dict=arg_dict),  # t40003模型監控
        't40001': functools.partial(T40001Monitor, arg_dict=arg_dict),  # t40001模型監控
        'nosaving': functools.partial(NoSavingMonitor, arg_dict=arg_dict),  # 註冊未存款模型監控
        't40004': functools.partial(T40004Monitor, arg_dict=arg_dict),  # t40004模型監控
        't40030': functools.partial(T40030Monitor, arg_dict=arg_dict),  # t40030模型監控
        'generate_label': functools.partial(GenerateLabel, arg_dict=arg_dict),  # t40004&t40030的label計算
    }
    task_function = task_map[task]
    try:
        st = time.time()
        m = task_function()
        logging.collect_audit_log('start get_source_data')
        m.get_source_data()
        logging.collect_audit_log('end get_source_data')
        if m.flag == False:
            logging.collect_audit_log('start calculate')
            m.calculate()
            logging.collect_audit_log('end calculate')
            logging.collect_audit_log('start output')
            m.output()
            logging.collect_audit_log('end output')
            et = time.time()
            print(f'cost of {task_function.func.__name__} Model {et - st} seconds')
    except Exception as e:
        traceback.print_exc()
        raise


def main(argv):
    try:
        logging = CloudLogging()
        opts, args = getopt.getopt(args=argv, shortopts='h:v:t:d:',
                                   longopts=['hall_id', 'hall_name=', 'task=', 'restore-date='])

        task = "healthy"
        result = None
        hall_id_list = None
        data_date = datetime.now().date()
        arg_dict = {
            'type': 'spanner',
        }
        for opt, arg in opts:
            if opt in ('-d', '--restore-date'):
                data_date = datetime.strptime(arg, '%Y-%m-%d').date() - timedelta(days=1)
            elif opt in ('-t', '--task'):
                task = str(arg)
            elif opt in ('-h', '--hall_id'):
                hall_id_list = [arg]
        if hall_id_list is not None:
            ssr_bq_adaptor = SsrBQAdaptor()
            whole_hall_list = ssr_bq_adaptor.get_data(SharedSql().get_hall_info(task, data_date, hall_id_list)).to_dict(orient='records')[0]
            arg_dict.update(whole_hall_list)
        else:
            arg_dict['hall'] = 'all'
            arg_dict['hall_id'] = '0'
            arg_dict['data_date'] = data_date
        arg_dict['domain_id'] = 0
        request_parameters = {'data_date': str(data_date), 'task': task, 'hall_id': arg_dict['hall']}
        logging.collect_audit_log(f'base params: data_date: {request_parameters}')
        start = time.time()

        logging.collect_audit_log(f'{task} start')
        work_func(task, arg_dict)
        logging.collect_audit_log(f'{task} is complete')
        logging.collect_audit_log(f'{task} end cost {time.time() - start}')
        result = "Success"

    except :
        result = "Failure"
        traceback.print_exc()
        print('執行錯誤.')
        raise
    finally:
        logging.send_audit_log(result='success', execute_detail=' \n'.join(logging.audit_log_list),
                               request_parameters=request_parameters,
                               service_name=f"ai_python_cdp_model_monitor", env=config.env, platform=Platform.AGENT_SYSTEM,
                               department=Department.CDP, team=Team.AI)
        if result == "Failure":
            logging.send_error_log(error_detail=traceback.format_exc(),
                                   request_parameters=request_parameters,
                                   service_name='ai_python_cdp_model_monitor',
                                   env=config.env, department=Department.CDP, team=Team.AI,
                                   platform=Platform.AGENT_SYSTEM)

if __name__ == '__main__':
        main(sys.argv[1:])
