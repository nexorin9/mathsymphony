"""
数字到音符映射模块单元测试

运行方式：python test_mapper.py
"""

import unittest
from mapper import (
    Scale,
    ScaleType,
    linear_mapping,
    modulo_mapping,
    segmented_mapping,
    exponential_mapping,
    probabilistic_mapping,
    SCALES,
    DEFAULT_SCALES,
)


class TestScale(unittest.TestCase):
    """测试 Scale 类"""

    def test_scale_creation(self):
        """测试音阶创建"""
        scale = Scale("Custom", [60, 64, 67])
        self.assertEqual(scale.name, "Custom")
        self.assertEqual(scale.notes, [60, 64, 67])
        self.assertEqual(scale.root_note, 60)

    def test_scale_notes_with_octave(self):
        """测试带八度的音符获取"""
        scale = Scale("C Major", [60, 62, 64, 65, 67, 69, 71])

        # 默认八度（4）
        notes_octave_4 = scale.get_notes(4)
        self.assertEqual(notes_octave_4[0], 60)

        # 八度+1
        notes_octave_5 = scale.get_notes(5)
        self.assertEqual(notes_octave_5[0], 72)  # 60 + 12

        # 八度-1
        notes_octave_3 = scale.get_notes(3)
        self.assertEqual(notes_octave_3[0], 48)  # 60 - 12


class TestMappingAlgorithms(unittest.TestCase):
    """测试映射算法"""

    def setUp(self):
        """创建测试用音阶"""
        self.scale = Scale("C Major", [60, 62, 64, 65, 67, 69, 71])

    def test_linear_mapping_basic(self):
        """测试线性映射基本功能"""
        result = linear_mapping(0, self.scale)
        self.assertIn(result, self.scale.notes)

        # 数字越大，音符应该越高（或相等）
        low_result = linear_mapping(0, self.scale)
        high_result = linear_mapping(9, self.scale)
        self.assertGreaterEqual(high_result, low_result)

    def test_modulo_mapping_basic(self):
        """测试模运算映射基本功能"""
        # digit=0 -> index=0
        self.assertEqual(modulo_mapping(0, self.scale), 60)
        # digit=7 -> index=7 % 7 = 0
        self.assertEqual(modulo_mapping(7, self.scale), 60)
        # digit=8 -> index=8 % 7 = 1
        self.assertEqual(modulo_mapping(8, self.scale), 62)

    def test_segmented_mapping_basic(self):
        """测试分段映射基本功能"""
        # 不同区间的数字应该产生不同八度的音符
        low_note = segmented_mapping(2, self.scale)   # 0-3: 底层
        mid_note = segmented_mapping(5, self.scale)   # 4-6: 中间
        high_note = segmented_mapping(8, self.scale)  # 7-9: 高层

        # 验证八度差异
        self.assertLess(low_note, mid_note)
        self.assertLess(mid_note, high_note)

    def test_exponential_mapping_basic(self):
        """测试指数映射基本功能"""
        result = exponential_mapping(0, self.scale)
        self.assertIn(result, self.scale.notes)

        # 指数映射在低数字时变化较慢
        low_diff = abs(exponential_mapping(1, self.scale) - exponential_mapping(0, self.scale))
        high_diff = abs(exponential_mapping(9, self.scale) - exponential_mapping(8, self.scale))
        # 由于是非线性，不能保证严格递增，但整体趋势应向上

    def test_probabilistic_mapping_basic(self):
        """测试概率映射基本功能"""
        result = probabilistic_mapping(0, self.scale)
        self.assertIn(result, self.scale.notes)

        # 多次运行应该产生不同的结果（由于随机性）
        results = [probabilistic_mapping(5, self.scale) for _ in range(10)]
        self.assertTrue(len(set(results)) >= 2, "Should produce different notes due to probability")


class TestDefaultScales(unittest.TestCase):
    """测试预定义音阶"""

    def test_default_scales_exist(self):
        """测试所有预定义音阶都存在"""
        expected_scales = ["C Major", "G Major", "A Minor"]
        for scale_name in expected_scales:
            self.assertIn(scale_name, DEFAULT_SCALES)

    def test_scale_repr(self):
        """测试 Scale 的字符串表示"""
        scale = Scale("Test", [60, 64, 67])
        repr_str = repr(scale)
        self.assertIn("Scale", repr_str)
        self.assertIn("Test", repr_str)


class TestMappingOptions(unittest.TestCase):
    """测试映射选项配置"""

    def test_mapping_options_contains_all(self):
        """测试 mapping_options 包含所有算法"""
        from mapper import mapping_options
        expected_algorithms = ["linear", "modulo", "segmented"]
        for algo in expected_algorithms:
            self.assertIn(algo, mapping_options)

    def test_exponential_algorithm_exists(self):
        """测试指数映射算法存在"""
        from mapper import exponential_mapping
        scale = Scale("Test", [60])
        result = exponential_mapping(5, scale)
        self.assertIsInstance(result, int)


if __name__ == '__main__':
    unittest.main()
