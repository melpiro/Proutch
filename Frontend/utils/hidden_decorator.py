
from functools import wraps

def hidden(default_value=None):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            if self.hidden:
                return default_value
            return func(self, *args, **kwargs)
        return wrapper

    # Supports @hidden without parentheses
    if callable(default_value):
        func = default_value
        default_value = None
        return decorator(func)
    return decorator