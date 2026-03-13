"""
MIDI 文件生成核心逻辑模块

使用 mido 库生成 MIDI 文件，将音符序列转换为可播放的 MIDI 格式。
"""

import os
from typing import List, Optional

try:
    import mido
    from mido import MidiFile, MidiTrack, Message
except ImportError as e:
    raise ImportError(
        "mido library is required. Install it with: pip install mido"
    ) from e


# 默认音轨配置
DEFAULT_TEMPO = 500000  # MIDI 默认速度：500000 微秒/四分音符（约 120 BPM）
DEFAULT_TIME_SIGNATURE = (4, 4)
DEFAULT_RESOLUTION = 96  # 每四分音符的 ticks 数


class Note:
    """
    音符类，表示一个 MIDI 音符

    Args:
        pitch: 音高（MIDI note number，0-127）
        duration: 时长（四分音符为单位，如 1.0 表示四分音符，0.5 表示八分音符）
        velocity: 音量（0-127，默认 64）
        start_time: 开始时间（四分音符为单位）
    """

    def __init__(
        self,
        pitch: int,
        duration: float = 1.0,
        velocity: int = 64,
        start_time: float = 0.0
    ):
        self.pitch = max(0, min(127, pitch))  # 限制在 MIDI 范围内
        self.duration = max(0.0, duration)
        self.velocity = max(0, min(127, velocity))
        self.start_time = start_time

    def __repr__(self) -> str:
        return f"Note(pitch={self.pitch}, duration={self.duration}, velocity={self.velocity})"

    def to_midi_message(self, time_offset: int) -> List[Message]:
        """
        转换为 MIDI 消息列表（note_on 和 note_off）

        Args:
            time_offset: 时间偏移量（ticks）

        Returns:
            list: 包含 note_on 和 note_off 的消息列表
        """
        # 计算时间增量（ticks）
        duration_ticks = int(self.duration * DEFAULT_RESOLUTION)

        messages = [
            Message('note_on', note=self.pitch, velocity=self.velocity,
                    time=0, channel=0),
            Message('note_off', note=self.pitch, velocity=0,
                    time=duration_ticks, channel=0)
        ]
        return messages


class Chord:
    """
    和弦类，表示一组同时播放的音符

    Args:
        root: 根音（MIDI note number）
        chord_type: 和弦类型（'major', 'minor', 'diminished', 'augmented'）
        duration: 时长
        velocity: 音量
        start_time: 开始时间
    """

    CHORD_INTERVALS = {
        'major': [0, 4, 7],      # 大三和弦：根音、大三度、纯五度
        'minor': [0, 3, 7],      # 小三和弦：根音、小三度、纯五度
        'diminished': [0, 3, 6], # 减三和弦：根音、小三度、减五度
        'augmented': [0, 4, 8],  # 增三和弦：根音、大三度、增五度
    }

    def __init__(
        self,
        root: int,
        chord_type: str = 'major',
        duration: float = 1.0,
        velocity: int = 64,
        start_time: float = 0.0
    ):
        self.root = root
        self.chord_type = chord_type
        self.duration = duration
        self.velocity = velocity
        self.start_time = start_time

    def get_notes(self) -> List[Note]:
        """
        获取和弦包含的所有音符

        Returns:
            list: Note 对象列表
        """
        intervals = self.CHORD_INTERVALS.get(self.chord_type, [0, 4, 7])
        return [
            Note(
                pitch=self.root + interval,
                duration=self.duration,
                velocity=self.velocity,
                start_time=self.start_time
            )
            for interval in intervals
        ]


def generate_midi(
    notes: List[Note],
    output_path: str,
    tempo: int = DEFAULT_TEMPO,
    time_signature: tuple = None,
    chord_support: bool = False
) -> str:
    """
    生成 MIDI 文件

    Args:
        notes: 音符列表
        output_path: 输出文件路径
        tempo: 每分钟拍数（默认 120）
        time_signature: 时间签名（默认 (4, 4)）
        chord_support: 是否支持和弦模式

    Returns:
        str: 生成的 MIDI 文件路径

    Raises:
        ValueError: 如果 notes 为空
    """
    if not notes:
        raise ValueError("Notes list cannot be empty")

    # 创建 MIDI 文件
    mid = MidiFile()
    mid.ticks_per_beat = DEFAULT_RESOLUTION

    # 添加时间签名（作为 MetaMessage）
    ts = time_signature or DEFAULT_TIME_SIGNATURE
    main_track = MidiTrack()
    main_track.append(mido.MetaMessage('time_signature', numerator=ts[0], denominator=ts[1]))
    main_track.append(mido.MetaMessage('track_name', name='Main Melody'))
    main_track.append(mido.MetaMessage('set_tempo', tempo=tempo))
    mid.tracks.append(main_track)

    # 添加和弦音轨（如果启用）
    if chord_support:
        chord_track = MidiTrack()
        chord_track.append(mido.MetaMessage('track_name', name='Chords'))
        chord_track.append(mido.MetaMessage('set_tempo', tempo=tempo))
        mid.tracks.append(chord_track)

    # 处理音符
    current_time = 0.0
    for note in notes:
        if chord_support and isinstance(note, Chord):
            # 和弦模式
            chord_notes = note.get_notes()
            for cn in chord_notes:
                # 添加 note_on（时间增量为 0）
                main_track.append(
                    Message('note_on', note=cn.pitch, velocity=cn.velocity, time=0)
                )
        else:
            # 单音符模式
            if isinstance(note, Note):
                # 计算时间增量（ticks），确保非负
                time_diff = note.start_time - current_time
                delta_time = max(0, int(time_diff * DEFAULT_RESOLUTION))

                main_track.append(
                    Message('note_on', note=note.pitch, velocity=note.velocity, time=delta_time)
                )

                # 添加 note_off
                duration_ticks = int(note.duration * DEFAULT_RESOLUTION)
                main_track.append(
                    Message('note_off', note=note.pitch, velocity=0, time=duration_ticks)
                )
                current_time = note.start_time + note.duration

    # 保存文件
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    mid.save(output_path)

    return output_path


def create_scale_sequence(
    scale_notes: List[int],
    pattern: str = 'ascending',
    octaves: int = 1
) -> List[Note]:
    """
    创建音阶序列作为测试用例

    Args:
        scale_notes: 音阶的音符列表
        pattern: 序列模式（'ascending', 'descending', 'oscillating'）
        octaves: 八度范围

    Returns:
        list: Note 对象列表
    """
    notes = []
    base_velocity = 64

    if pattern == 'ascending':
        for octave in range(octaves):
            for i, note_val in enumerate(scale_notes):
                pitch = note_val + octave * 12
                duration = 0.5 if i % 2 == 0 else 1.0
                notes.append(Note(pitch=pitch, duration=duration, velocity=base_velocity))

    elif pattern == 'descending':
        for octave in range(octaves - 1, -1, -1):
            for i, note_val in enumerate(reversed(scale_notes)):
                pitch = note_val + octave * 12
                duration = 0.5 if i % 2 == 0 else 1.0
                notes.append(Note(pitch=pitch, duration=duration, velocity=base_velocity))

    elif pattern == 'oscillating':
        # 上下 oscillate
        for octave in range(octaves):
            # 升序
            for note_val in scale_notes:
                pitch = note_val + octave * 12
                notes.append(Note(pitch=pitch, duration=0.25, velocity=base_velocity))
            # 降序
            for note_val in reversed(scale_notes):
                pitch = note_val + (octave + 1) * 12
                notes.append(Note(pitch=pitch, duration=0.25, velocity=base_velocity))

    return notes


def create_constant_sequence(
    digits: List[int],
    scale_notes: List[int],
    algorithm: str = 'linear'
) -> List[Note]:
    """
    将数字序列转换为音符序列

    Args:
        digits: 数字列表（0-9）
        scale_notes: 音阶的音符列表
        algorithm: 映射算法名称

    Returns:
        list: Note 对象列表
    """
    from .mapper import linear_mapping, modulo_mapping, segmented_mapping

    algorithms = {
        'linear': linear_mapping,
        'modulo': modulo_mapping,
        'segmented': segmented_mapping,
    }

    algo_func = algorithms.get(algorithm, modulo_mapping)
    scale = type('Scale', (), {'notes': scale_notes})()

    notes = []
    start_time = 0.0
    for digit in digits:
        pitch = algo_func(digit, scale)
        note = Note(pitch=pitch, duration=0.5, velocity=64, start_time=start_time)
        notes.append(note)
        start_time += 0.5

    return notes


# 预定义的默认音阶
DEFAULT_SCALES = {
    'C Major': [60, 62, 64, 65, 67, 69, 71],
    'G Major': [55, 57, 59, 60, 62, 64, 65],
    'A Minor': [45, 47, 49, 50, 52, 54, 55],
}
