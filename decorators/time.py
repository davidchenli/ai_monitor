from datetime import datetime
from functools import wraps

import pytz


def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = datetime.now(pytz.timezone('Asia/Taipei'))

        args_str = ', '.join(map(repr, args))
        kwargs_str = ', '.join(f"{key}={value!r}" for key, value in kwargs.items())

        if hasattr(func, '__qualname__'):
            timer_name = f"{func.__qualname__.rsplit('.', 1)[0]}.{func.__name__}"
        else:
            timer_name = func.__name__

        param_list = []
        if args_str != "":
            param_list.append(args_str)
        if kwargs_str != "":
            param_list.append(kwargs_str)
        param = ', '.join(param_list)

        print(f"Start {timer_name} with parameters: {param} at {start.isoformat()} ......")

        result = func(*args, **kwargs)

        end = datetime.now(pytz.timezone('Asia/Taipei'))
        print(f"End {timer_name} at {end.isoformat()}, duration: {end - start}")
        return result

    return wrapper
