"""
MIDI 生成核心逻辑模块单元测试

运行方式：python test_composer.py
"""

import unittest
import os
import tempfile
import shutil

from composer import Note, Chord, generate_midi, create_scale_sequence, create_constant_sequence


class TestNote(unittest.TestCase):
    """测试 Note 类"""

    def test_note_creation(self):
        """测试音符创建"""
        note = Note(pitch=60, duration=1.0, velocity=64)
        self.assertEqual(note.pitch, 60)
        self.assertEqual(note.duration, 1.0)
        self.assertEqual(note.velocity, 64)

    def test_note_clamping(self):
        """测试音符值范围限制"""
        note_low = Note(pitch=-5, duration=1.0)
        self.assertEqual(note_low.pitch, 0)  # 应该被限制为最小值

        note_high = Note(pitch=200, duration=1.0)
        self.assertEqual(note_high.pitch, 127)  # 应该被限制为最大值

    def test_note_repr(self):
        """测试音符字符串表示"""
        note = Note(pitch=60, duration=0.5, velocity=100)
        repr_str = repr(note)
        self.assertIn("Note", repr_str)
        self.assertIn("pitch=60", repr_str)


class TestChord(unittest.TestCase):
    """测试 Chord 类"""

    def test_major_chord(self):
        """测试大三和弦"""
        chord = Chord(root=60, chord_type='major')
        notes = chord.get_notes()
        self.assertEqual(len(notes), 3)
        # C Major: C(60), E(64), G(67)
        self.assertEqual([n.pitch for n in notes], [60, 64, 67])

    def test_minor_chord(self):
        """测试小三和弦"""
        chord = Chord(root=60, chord_type='minor')
        notes = chord.get_notes()
        # C Minor: C(60), Eb(63), G(67)
        self.assertEqual([n.pitch for n in notes], [60, 63, 67])

    def test_diminished_chord(self):
        """测试减三和弦"""
        chord = Chord(root=60, chord_type='diminished')
        notes = chord.get_notes()
        # C Diminished: C(60), Eb(63), Gb(66)
        self.assertEqual([n.pitch for n in notes], [60, 63, 66])

    def test_augmented_chord(self):
        """测试增三和弦"""
        chord = Chord(root=60, chord_type='augmented')
        notes = chord.get_notes()
        # C Augmented: C(60), E(64), G#(68)
        self.assertEqual([n.pitch for n in notes], [60, 64, 68])


class TestGenerateMIDI(unittest.TestCase):
    """测试 generate_midi 函数"""

    def setUp(self):
        """创建临时目录"""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时文件"""
        shutil.rmtree(self.test_dir)

    def test_generate_simple_midi(self):
        """测试生成简单 MIDI 文件"""
        notes = [
            Note(pitch=60, duration=1.0),  # C4
            Note(pitch=62, duration=1.0),  # D4
            Note(pitch=64, duration=1.0),  # E4
        ]

        output_path = os.path.join(self.test_dir, 'test_simple.mid')
        result = generate_midi(notes, output_path)

        self.assertEqual(result, output_path)
        self.assertTrue(os.path.exists(output_path))
        self.assertGreater(os.path.getsize(output_path), 0)

    def test_generate_with_tempo(self):
        """测试自定义速度的 MIDI 文件"""
        notes = [Note(pitch=60, duration=1.0)]
        output_path = os.path.join(self.test_dir, 'test_tempo.mid')

        result = generate_midi(notes, output_path, tempo=600000)
        self.assertTrue(os.path.exists(output_path))

    def test_generate_with_chord_support(self):
        """测试启用和弦支持的 MIDI 文件"""
        notes = [
            Note(pitch=60, duration=1.0),
            Chord(root=64, chord_type='major', duration=2.0),  # E Major
        ]
        output_path = os.path.join(self.test_dir, 'test_chord.mid')

        result = generate_midi(notes, output_path, chord_support=True)
        self.assertTrue(os.path.exists(output_path))

    def test_empty_notes_raises_error(self):
        """测试空 notes 列表抛出错误"""
        output_path = os.path.join(self.test_dir, 'test_empty.mid')
        with self.assertRaises(ValueError):
            generate_midi([], output_path)

    def test_create_scale_sequence(self):
        """测试音阶序列生成"""
        scale_notes = [60, 62, 64, 65, 67, 69, 71]  # C Major
        notes = create_scale_sequence(scale_notes, pattern='ascending', octaves=1)

        self.assertEqual(len(notes), 7)
        self.assertEqual(notes[0].pitch, 60)
        self.assertEqual(notes[-1].pitch, 71)

    def test_create_constant_sequence(self):
        """测试常数序列生成"""
        digits = [3, 1, 4, 1, 5]  # π 的前几位
        scale_notes = [60, 62, 64, 65, 67, 69, 71]

        notes = create_constant_sequence(digits, scale_notes, algorithm='modulo')
        self.assertEqual(len(notes), 5)
        # 验证生成了 Note 对象
        for note in notes:
            self.assertIsInstance(note, Note)


if __name__ == '__main__':
    unittest.main()
