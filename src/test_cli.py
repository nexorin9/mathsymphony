"""
CLI 工具单元测试

运行方式：python test_cli.py
"""

import unittest
import argparse
from io import StringIO
import sys

# 测试导入
try:
    from cli import main, get_constant_digits, ALGORITHMS, DEFAULT_DIGITS, DEFAULT_ALGORITHM
    CLI_AVAILABLE = True
except ImportError as e:
    print(f"CLI 导入失败: {e}")
    CLI_AVAILABLE = False


@unittest.skipUnless(CLI_AVAILABLE, "CLI 模块不可用")
class TestCLI(unittest.TestCase):
    """测试 CLI 功能"""

    def test_get_constant_digits_pi(self):
        """测试获取 π 的数字"""
        digits = get_constant_digits('pi', 10)
        self.assertEqual(len(digits), 10)
        # π = 3.1415926535...
        self.assertEqual(digits[:5], [1, 4, 1, 5, 9])

    def test_get_constant_digits_e(self):
        """测试获取 e 的数字"""
        digits = get_constant_digits('e', 10)
        self.assertEqual(len(digits), 10)
        # e = 2.7182818284...
        self.assertEqual(digits[:5], [7, 1, 8, 2, 8])

    def test_get_constant_digits_sqrt2(self):
        """测试获取 √2 的数字"""
        digits = get_constant_digits('sqrt2', 10)
        self.assertEqual(len(digits), 10)
        # √2 = 1.4142135623...
        self.assertEqual(digits[:5], [4, 1, 4, 2, 1])

    def test_get_constant_digits_golden_ratio(self):
        """测试获取黄金分割的数字"""
        digits = get_constant_digits('phi', 10)
        self.assertEqual(len(digits), 10)
        # Φ = 1.6180339887...
        self.assertEqual(digits[:5], [6, 1, 8, 0, 3])

    def test_get_constant_digits_tau(self):
        """测试获取 τ (2π) 的数字"""
        digits = get_constant_digits('tau', 10)
        self.assertEqual(len(digits), 10)
        # τ = 6.2831853071...
        self.assertEqual(digits[:5], [2, 8, 3, 1, 8])

    def test_invalid_constant(self):
        """测试无效常数名称"""
        with self.assertRaises(ValueError):
            get_constant_digits('invalid', 10)

    def test_zero_digits(self):
        """测试零位数字"""
        digits = get_constant_digits('pi', 0)
        self.assertEqual(digits, [])

    def test_negative_digits(self):
        """测试负数位数字"""
        digits = get_constant_digits('pi', -5)
        self.assertEqual(digits, [])


@unittest.skipUnless(CLI_AVAILABLE, "CLI 模块不可用")
class TestAlgorithmMapping(unittest.TestCase):
    """测试算法映射"""

    def test_linear_algorithm_exists(self):
        """测试线性映射算法存在"""
        self.assertIn('linear', ALGORITHMS)

    def test_modulo_algorithm_exists(self):
        """测试模运算映射算法存在"""
        self.assertIn('modulo', ALGORITHMS)

    def test_segmented_algorithm_exists(self):
        """测试分段映射算法存在"""
        self.assertIn('segmented', ALGORITHMS)

    def test_exponential_algorithm_exists(self):
        """测试指数映射算法存在"""
        self.assertIn('exponential', ALGORITHMS)


if __name__ == '__main__':
    unittest.main()
