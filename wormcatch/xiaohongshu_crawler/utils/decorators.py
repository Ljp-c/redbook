"""
模块名称: decorators.py
模块描述: 通用装饰器集合
作者: Assistant
创建日期: 2026-02-11
修改记录:
    - 2026-02-11: 初始版本，实现各种通用装饰器
"""

import functools
import time
import typing
from typing import Any, Callable, Optional, Tuple, Type, Union

from xiaohongshu_crawler.utils.exceptions import DataValidationError
from xiaohongshu_crawler.utils.logger import get_logger

logger = get_logger(__name__)


# Type aliases for better readability
FuncType = Callable[..., Any]
ReturnType = Any
DecoratorType = Callable[[FuncType], FuncType]


def retry(
    max_attempts: int = 3,
    delay_seconds: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable[[Exception, int], None]] = None,
) -> DecoratorType:
    """
    重试装饰器（支持指数退避）

    当函数抛出指定异常时，自动进行重试，支持指数退避策略

    Args:
        max_attempts: 最大重试次数
        delay_seconds: 初始延迟时间(秒)
        backoff_factor: 退避因子，每次重试延迟时间乘以该因子
        exceptions: 需要捕获的异常类型元组
        on_retry: 重试时的回调函数，接收异常和重试次数

    Returns:
        装饰器函数

    Example:
        >>> @retry(max_attempts=3, delay_seconds=1, backoff_factor=2)
        ... def fetch_data():
        ...     return requests.get(url)
    """

    def decorator(func: FuncType) -> FuncType:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> ReturnType:
            current_delay = delay_seconds
            last_exception = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except exceptions as e:
                    last_exception = e

                    if attempt == max_attempts:
                        logger.error(
                            f"Function {func.__name__} failed after "
                            f"{max_attempts} attempts: {e}"
                        )
                        raise

                    logger.warning(
                        f"Function {func.__name__} failed on attempt "
                        f"{attempt}/{max_attempts}: {e}. Retrying in {current_delay:.2f}s..."
                    )

                    # 执行重试回调
                    if on_retry:
                        try:
                            on_retry(e, attempt)
                        except Exception as callback_error:
                            logger.warning(f"Retry callback error: {callback_error}")

                    # 延迟后重试
                    time.sleep(current_delay)
                    current_delay *= backoff_factor

            # 理论上不会执行到这里
            raise last_exception

        return wrapper

    return decorator


def timer(func: FuncType) -> FuncType:
    """
    执行计时装饰器

    记录函数的执行耗时

    Args:
        func: 被装饰的函数

    Returns:
        包装后的函数

    Example:
        >>> @timer
        ... def slow_function():
        ...     time.sleep(1)
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> ReturnType:
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            elapsed_time = time.time() - start_time
            logger.debug(f"Function {func.__name__} took {elapsed_time:.3f}s")

    return wrapper


def log_exception(func: FuncType) -> FuncType:
    """
    异常日志装饰器

    捕获并记录函数执行过程中的异常

    Args:
        func: 被装饰的函数

    Returns:
        包装后的函数

    Example:
        >>> @log_exception
        ... def risky_operation():
        ...     raise ValueError("Something went wrong")
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> ReturnType:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(
                f"Exception in {func.__name__}: {type(e).__name__}: {e}",
                exc_info=True
            )
            raise

    return wrapper


def rate_limit(
    max_calls: int = 10,
    period: float = 60.0,
) -> DecoratorType:
    """
    频率限制装饰器

    限制函数的调用频率

    Args:
        max_calls: 周期内最大调用次数
        period: 时间周期(秒)

    Returns:
        装饰器函数

    Example:
        >>> @rate_limit(max_calls=5, period=60)
        ... def api_call():
        ...     return requests.get(url)
    """

    def decorator(func: FuncType) -> FuncType:
        calls: list[float] = []

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> ReturnType:
            now = time.time()

            # 清理过期的调用记录
            calls[:] = [call_time for call_time in calls if now - call_time < period]

            # 检查是否超过限制
            if len(calls) >= max_calls:
                wait_time = period - (now - calls[0])
                logger.warning(
                    f"Rate limit exceeded for {func.__name__}, "
                    f"waiting {wait_time:.2f}s"
                )
                time.sleep(wait_time)
                return wrapper(*args, **kwargs)

            # 记录调用时间
            calls.append(now)

            return func(*args, **kwargs)

        return wrapper

    return decorator


def validate_params(
    validators: Optional[dict[str, Callable[[Any], bool]]] = None,
) -> DecoratorType:
    """
    参数校验装饰器

    对函数参数进行校验

    Args:
        validators: 参数校验函数字典，键为参数名，值为校验函数

    Returns:
        装饰器函数

    Example:
        >>> def positive_number(value):
        ...     return isinstance(value, (int, float)) and value > 0
        ...
        >>> @validate_params({"x": positive_number, "y": positive_number})
        ... def divide(x, y):
        ...     return x / y
    """

    def decorator(func: FuncType) -> FuncType:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> ReturnType:
            if validators:
                # 获取函数签名
                sig = inspect.signature(func)
                bound_args = sig.bind(*args, **kwargs)
                bound_args.apply_defaults()

                # 校验参数
                for param_name, validator in validators.items():
                    if param_name in bound_args.arguments:
                        value = bound_args.arguments[param_name]
                        if not validator(value):
                            raise DataValidationError(
                                f"Invalid value for parameter '{param_name}': {value}"
                            )

            return func(*args, **kwargs)

        return wrapper

    return decorator


# 导入必要的模块
import inspect


# 便捷组合装饰器
def safe_api_call(
    max_retries: int = 3,
    rate_calls: int = 10,
    rate_period: float = 60.0,
) -> DecoratorType:
    """
    安全API调用装饰器（组合重试和频率限制）

    Args:
        max_retries: 最大重试次数
        rate_calls: 周期内最大调用次数
        rate_period: 时间周期(秒)

    Returns:
        装饰器函数

    Example:
        >>> @safe_api_call(max_retries=3, rate_calls=5, rate_period=60)
        ... def api_request():
        ...     return requests.get(api_url)
    """

    def decorator(func: FuncType) -> FuncType:
        # 应用多个装饰器
        decorated = retry(
            max_attempts=max_retries,
            exceptions=(ConnectionError, TimeoutError),
        )(func)
        decorated = rate_limit(
            max_calls=rate_calls,
            period=rate_period,
        )(decorated)
        decorated = log_exception(decorated)
        decorated = timer(decorated)
        return decorated

    return decorator
