"""
数学常数定义模块

提供常见数学常数（π, e, √2, Φ, τ）的高精度数字计算功能。
"""

import math
from decimal import Decimal, getcontext


# 设置高精度计算上下文
getcontext().prec = 500


def get_pi_digits(n: int) -> list[int]:
    """
    返回 π 的前 n 位数字列表（不包括整数部分的 '3'）

    Args:
        n: 需要返回的小数位数

    Returns:
        list[int]: π 的小数部分前 n 位数字列表
    """
    if n <= 0:
        return []

    # 使用 BBP 公式计算 π 的十六进制数字（ Bailey-Borwein-Plouffe formula）
    # 然后转换为十进制

    # 更简单的方法：使用 Decimal 计算
    pi_decimal = Decimal(str(math.pi))
    result = []
    # 获取小数部分
    fractional_part = float(pi_decimal - 3)

    for _ in range(n):
        fractional_part *= 10
        digit = int(fractional_part)
        result.append(digit)
        fractional_part -= digit

    return result


def get_e_digits(n: int) -> list[int]:
    """
    返回 e 的前 n 位数字列表（不包括整数部分的 '2'）

    Args:
        n: 需要返回的小数位数

    Returns:
        list[int]: e 的小数部分前 n 位数字列表
    """
    if n <= 0:
        return []

    # 使用泰勒级数计算 e: e = sum(1/k! for k in range(0, infinity))
    # 简单方法：使用 Decimal
    e_decimal = Decimal(str(math.e))
    result = []
    fractional_part = float(e_decimal - 2)

    for _ in range(n):
        fractional_part *= 10
        digit = int(fractional_part)
        result.append(digit)
        fractional_part -= digit

    return result


def get_sqrt2_digits(n: int) -> list[int]:
    """
    返回 √2 的前 n 位数字列表（不包括整数部分的 '1'）

    Args:
        n: 需要返回的小数位数

    Returns:
        list[int]: √2 的小数部分前 n 位数字列表
    """
    if n <= 0:
        return []

    sqrt2_decimal = Decimal(str(math.sqrt(2)))
    result = []
    fractional_part = float(sqrt2_decimal - 1)

    for _ in range(n):
        fractional_part *= 10
        digit = int(fractional_part)
        result.append(digit)
        fractional_part -= digit

    return result


def get_golden_ratio_digits(n: int) -> list[int]:
    """
    返回黄金分割 Φ 的前 n 位数字列表（不包括整数部分的 '1'）

    Φ = (1 + √5) / 2 ≈ 1.618...

    Args:
        n: 需要返回的小数位数

    Returns:
        list[int]: Φ 的小数部分前 n 位数字列表
    """
    if n <= 0:
        return []

    phi = (1 + math.sqrt(5)) / 2
    result = []
    fractional_part = float(phi - 1)

    for _ in range(n):
        fractional_part *= 10
        digit = int(fractional_part)
        result.append(digit)
        fractional_part -= digit

    return result


def get_tau_digits(n: int) -> list[int]:
    """
    返回 τ (2π) 的前 n 位数字列表（不包括整数部分的 '6'）

    τ = 2π ≈ 6.283185...

    Args:
        n: 需要返回的小数位数

    Returns:
        list[int]: τ 的小数部分前 n 位数字列表
    """
    if n <= 0:
        return []

    tau = 2 * math.pi
    result = []
    fractional_part = float(tau - 6)

    for _ in range(n):
        fractional_part *= 10
        digit = int(fractional_part)
        result.append(digit)
        fractional_part -= digit

    return result


# 常数名称映射
CONSTANTS_MAP = {
    'pi': ('π', get_pi_digits),
    'e': ('e', get_e_digits),
    'sqrt2': ('√2', get_sqrt2_digits),
    'phi': ('Φ', get_golden_ratio_digits),
    'tau': ('τ', get_tau_digits),
}

# 默认常数列表
DEFAULT_CONSTANTS = ['pi', 'e', 'sqrt2', 'phi', 'tau']
