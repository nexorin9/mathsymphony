"""
数学常数模块单元测试

运行方式：python test_constants.py
"""

import unittest
from constants import (
    get_pi_digits,
    get_e_digits,
    get_sqrt2_digits,
    get_golden_ratio_digits,
    get_tau_digits,
)


class TestMathConstants(unittest.TestCase):
    """测试数学常数计算函数"""

    def test_get_pi_digits_basic(self):
        """测试 π 的基本数字"""
        digits = get_pi_digits(10)
        # π = 3.1415926535...
        expected = [1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        self.assertEqual(digits, expected)

    def test_get_e_digits_basic(self):
        """测试 e 的基本数字"""
        digits = get_e_digits(10)
        # e = 2.7182818284...
        expected = [7, 1, 8, 2, 8, 1, 8, 2, 8, 4]
        self.assertEqual(digits, expected)

    def test_get_sqrt2_digits_basic(self):
        """测试 √2 的基本数字"""
        digits = get_sqrt2_digits(10)
        # √2 = 1.4142135623...
        expected = [4, 1, 4, 2, 1, 3, 5, 6, 2, 3]
        self.assertEqual(digits, expected)

    def test_get_golden_ratio_digits_basic(self):
        """测试黄金分割 Φ 的基本数字"""
        digits = get_golden_ratio_digits(10)
        # Φ = 1.6180339887...
        expected = [6, 1, 8, 0, 3, 3, 9, 8, 8, 7]
        self.assertEqual(digits, expected)

    def test_get_tau_digits_basic(self):
        """测试 τ (2π) 的基本数字"""
        digits = get_tau_digits(10)
        # τ = 6.2831853071...
        expected = [2, 8, 3, 1, 8, 5, 3, 0, 7, 1]
        self.assertEqual(digits, expected)

    def test_zero_digits(self):
        """测试 n=0 的边界情况"""
        self.assertEqual(get_pi_digits(0), [])
        self.assertEqual(get_e_digits(0), [])
        self.assertEqual(get_sqrt2_digits(0), [])
        self.assertEqual(get_golden_ratio_digits(0), [])
        self.assertEqual(get_tau_digits(0), [])

    def test_negative_digits(self):
        """测试负数输入的边界情况"""
        self.assertEqual(get_pi_digits(-1), [])
        self.assertEqual(get_e_digits(-1), [])

    def test_single_digit(self):
        """测试单个数字返回"""
        pi_digit = get_pi_digits(1)
        self.assertEqual(pi_digit, [1])

    def test_longer_sequence(self):
        """测试较长数字序列"""
        digits = get_pi_digits(50)
        self.assertEqual(len(digits), 50)
        # 验证前几位正确性
        self.assertEqual(digits[:6], [1, 4, 1, 5, 9, 2])


if __name__ == '__main__':
    unittest.main()
