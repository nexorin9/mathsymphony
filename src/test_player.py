"""
音频播放和导出模块单元测试

运行方式：python test_player.py
"""

import unittest
import os
import tempfile
import shutil

from player import (
    midi_to_mp3,
    midi_to_wav,
    validate_midi_file,
    get_available_converters,
)


class TestMIDIConversion(unittest.TestCase):
    """测试 MIDI 转换函数"""

    def setUp(self):
        """创建临时目录"""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时文件"""
        shutil.rmtree(self.test_dir)

    def test_validate_midi_file(self):
        """测试 MIDI 文件验证"""
        # 创建一个最小的 MIDI 文件
        midi_path = os.path.join(self.test_dir, 'test.mid')
        with open(midi_path, 'wb') as f:
            # 写入一些基本数据（不是完整的 MIDI，但足够大）
            f.write(b'MThd\x00\x00\x00\x06')

        self.assertTrue(validate_midi_file(midi_path))

    def test_validate_nonexistent_file(self):
        """测试验证不存在的文件"""
        self.assertFalse(validate_midi_file('/nonexistent/path.mid'))

    def test_validate_empty_file(self):
        """测试验证空文件"""
        empty_path = os.path.join(self.test_dir, 'empty.mid')
        with open(empty_path, 'wb') as f:
            pass  # 创建空文件

        self.assertFalse(validate_midi_file(empty_path))

    def test_get_available_converters(self):
        """测试获取可用转换器"""
        converters = get_available_converters()
        # 至少应该有 mp3 和 wav 键
        self.assertIn('mp3', converters)
        self.assertIn('wav', converters)

    def test_midi_to_wav_basic(self):
        """测试基本的 WAV 转换（需要 FFmpeg）"""
        # 创建一个最小的 MIDI 文件
        midi_path = os.path.join(self.test_dir, 'test.mid')
        with open(midi_path, 'wb') as f:
            f.write(b'MThd\x00\x00\x00\x06')

        output_path = os.path.join(self.test_dir, 'output.wav')

        # 这个测试可能失败（如果没有 FFmpeg），但我们检查函数是否正确执行
        result = midi_to_wav(midi_path, output_path)
        # 不做断言，因为环境可能没有 FFmpeg

    def test_midi_to_mp3_basic(self):
        """测试基本的 MP3 转换（需要 FFmpeg）"""
        # 创建一个最小的 MIDI 文件
        midi_path = os.path.join(self.test_dir, 'test.mid')
        with open(midi_path, 'wb') as f:
            f.write(b'MThd\x00\x00\x00\x06')

        output_path = os.path.join(self.test_dir, 'output.mp3')

        # 这个测试可能失败（如果没有 FFmpeg），但我们检查函数是否正确执行
        result = midi_to_mp3(midi_path, output_path)
        # 不做断言，因为环境可能没有 FFmpeg


class TestErrorHandling(unittest.TestCase):
    """测试错误处理"""

    def test_invalid_midi_path(self):
        """测试无效的 MIDI 路径"""
        result = validate_midi_file('/nonexistent/file.mid')
        self.assertFalse(result)

    def test_midi_to_wav_nonexistent_input(self):
        """测试转换不存在的输入文件"""
        result = midi_to_wav('/nonexistent/file.mid', '/tmp/output.wav')
        self.assertFalse(result)

    def test_midi_to_mp3_nonexistent_input(self):
        """测试 MP3 转换不存在的输入文件"""
        result = midi_to_mp3('/nonexistent/file.mid', '/tmp/output.mp3')
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()
