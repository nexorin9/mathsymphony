"""
数字到音符映射模块

提供多种数字→MIDI note的映射算法，将数学常数转换为音乐旋律。
"""

from enum import Enum


class ScaleType(Enum):
    """预定义音阶类型"""
    C_MAJOR = "C Major"
    G_MAJOR = "G Major"
    D_MINOR = "D Minor"
    A_MINOR = "A Minor"
    E_MINOR = "E Minor"
    F_MAJOR = "F Major"
    B_FLAT_MAJOR = "Bb Major"


# 音阶定义：每个音阶的音符（MIDI note numbers）
# MIDI note 60 = C4 (中央C)，频率约 261.63 Hz
SCALES = {
    ScaleType.C_MAJOR: [60, 62, 64, 65, 67, 69, 71],  # C D E F G A B
    ScaleType.G_MAJOR: [55, 57, 59, 60, 62, 64, 65],  # G A B C D E F#
    ScaleType.D_MINOR: [53, 55, 56, 58, 60, 61, 63],  # D E F G A Bb
    ScaleType.A_MINOR: [45, 47, 49, 50, 52, 54, 55],  # A B C D E F G
    ScaleType.E_MINOR: [40, 42, 44, 45, 47, 49, 50],  # E F# G A B C D
    ScaleType.F_MAJOR: [53, 55, 57, 58, 60, 62, 64],  # F G A Bb C D E
    ScaleType.B_FLAT_MAJOR: [49, 51, 53, 54, 56, 58, 60],  # Bb C D Eb F G A
}

# 标准音符名称映射（用于调试和显示）
NOTE_NAMES = {
    0: "C", 1: "C#", 2: "D", 3: "D#", 4: "E", 5: "F",
    6: "F#", 7: "G", 8: "G#", 9: "A", 10: "A#", 11: "B"
}


class Scale:
    """
    音阶类，表示一个音乐音阶

    Args:
        name: 音阶名称
        notes: MIDI note numbers 列表
        scale_type: ScaleType 枚举类型（可选）
    """

    def __init__(self, name: str, notes: list[int], scale_type: ScaleType = None):
        self.name = name
        self.notes = notes
        self.scale_type = scale_type
        self.root_note = notes[0] if notes else 60

    def get_notes(self, octave: int = 4) -> list[int]:
        """
        获取指定八度的音符列表

        Args:
            octave: 八度编号（默认 4，即中央C附近）

        Returns:
            list[int]: 指定八度的 MIDI note numbers
        """
        octave_offset = (octave - 4) * 12
        return [note + octave_offset for note in self.notes]

    def map_digit(self, digit: int, algorithm: str = "linear") -> int:
        """
        将单个数字映射到音符

        Args:
            digit: 0-9 的数字
            algorithm: 映射算法名称

        Returns:
            int: 映射得到的 MIDI note number
        """
        algorithms = {
            "linear": linear_mapping,
            "modulo": modulo_mapping,
            "segmented": segmented_mapping,
        }

        algo_func = algorithms.get(algorithm, linear_mapping)
        return algo_func(digit, self)

    def __repr__(self) -> str:
        return f"Scale({self.name}, notes={self.notes})"


# 映射算法配置字典
mapping_options = {
    "linear": "线性映射：数字按比例映射到音阶",
    "modulo": "模运算映射：使用模运算循环音阶",
    "segmented": "分段映射：不同数字范围映射到不同八度",
}


def linear_mapping(digit: int, scale: Scale) -> int:
    """
    线性映射算法

    将数字 0-9 按比例线性映射到音阶的音符范围

    Args:
        digit: 0-9 的数字
        scale: Scale 对象

    Returns:
        int: 映射得到的 MIDI note number
    """
    if not scale.notes:
        return 60

    notes = scale.notes
    min_note = min(notes)
    max_note = max(notes)

    # 将 0-9 映射到音阶范围
    ratio = digit / 9.0
    note_range = max_note - min_note
    mapped_note = min_note + int(ratio * note_range)

    # 找到最接近的音阶音符
    closest_note = min(notes, key=lambda n: abs(n - mapped_note))

    return closest_note


def modulo_mapping(digit: int, scale: Scale) -> int:
    """
    模运算映射算法

    使用 digit % len(scale.notes) 选择音符，实现循环效果

    Args:
        digit: 0-9 的数字
        scale: Scale 对象

    Returns:
        int: 映射得到的 MIDI note number
    """
    if not scale.notes:
        return 60

    index = digit % len(scale.notes)
    return scale.notes[index]


def segmented_mapping(digit: int, scale: Scale) -> int:
    """
    分段映射算法

    根据数字范围映射到不同八度：
    - 0-3: 底层八度
    - 4-6: 中间八度
    - 7-9: 高层八度

    Args:
        digit: 0-9 的数字
        scale: Scale 对象

    Returns:
        int: 映射得到的 MIDI note number
    """
    if not scale.notes:
        return 60

    # 确定八度偏移
    if digit <= 3:
        octave_offset = -12  # 底层
    elif digit <= 6:
        octave_offset = 0   # 中间
    else:
        octave_offset = 12  # 高层

    notes_with_octave = [n + octave_offset for n in scale.notes]
    index = digit % len(notes_with_octave)
    return notes_with_octave[index]


def exponential_mapping(digit: int, scale: Scale) -> int:
    """
    指数映射算法

    使用指数函数进行非线性映射，低音区更密集

    Args:
        digit: 0-9 的数字
        scale: Scale 对象

    Returns:
        int: 映射得到的 MIDI note number
    """
    if not scale.notes:
        return 60

    notes = scale.notes
    min_note = min(notes)
    max_note = max(notes)
    note_range = max_note - min_note

    # 指数映射：使用幂函数
    # digit=0 -> ratio=0, digit=9 -> ratio=1
    ratio = (digit / 9.0) ** 2  # 平方映射，低音区更密集

    mapped_note = min_note + int(ratio * note_range)

    closest_note = min(notes, key=lambda n: abs(n - mapped_note))
    return closest_note


def probabilistic_mapping(digit: int, scale: Scale) -> int:
    """
    概率加权映射算法

    根据数字大小调整音符选择的概率权重
    数字越大，越倾向于高音区的音符

    Args:
        digit: 0-9 的数字
        scale: Scale 对象

    Returns:
        int: 映射得到的 MIDI note number（基于概率加权）
    """
    if not scale.notes:
        return 60

    notes = scale.notes
    n_notes = len(notes)

    # 计算权重：digit 越大，高音区权重越高
    weights = []
    for i, _ in enumerate(notes):
        center_idx = (n_notes - 1) / 2.0  # 中间索引
        distance = abs(i - center_idx)
        base_weight = 1.0

        if digit <= 4:
            # 倾向低音：离中间越远权重越高（两端）
            weight = base_weight * (1 + 0.3 * (n_notes - 1 - distance))
        else:
            # 倾向高音：离中心越近权重越高
            weight = base_weight * (1 + 0.5 * distance)

        weights.append(weight)

    # 归一化权重并选择音符
    total_weight = sum(weights)
    cumulative_weights = []
    cumsum = 0
    for w in weights:
        cumsum += w / total_weight
        cumulative_weights.append(cumsum)

    import random
    rand_val = random.random()
    selected_index = 0
    for i, cw in enumerate(cumulative_weights):
        if rand_val <= cw:
            selected_index = i
            break

    return notes[selected_index]


def get_instrument_options() -> dict[str, int]:
    """
    获取可用的音色选项（MIDI Program Change numbers）

    Returns:
        dict: 音色名称到 Program Number 的映射
    """
    return {
        "acoustic_grand_piano": 0,       # 三角钢琴
        "bright_acoustic": 1,            # 明亮钢琴
        "electric_guitar_clean": 27,     # 清音电吉他
        "electric_guitar_muted": 28,     # 哔音电吉他
        "overdriven_guitar": 30,         # 过载吉他
        "acoustic_bass": 46,             # 原声贝斯
        "orchestral_harp": 48,           # 竖琴
        "strings_1_combined": 49,        # 弦乐合奏1
        "strings_2_combined": 50,        # 弦乐合奏2
        "choir_aahs": 52,                # 合唱"啊"
        "orchestra_hits": 55,            # 管弦乐冲击
        "synth_bass_1": 88,              # 合成贝斯1
        "lead_synth_1": 96,              # 主音合成器1
        "sfx_lightning": 110,            # 风暴音效
    }


def get_octave_shift_options() -> dict[str, int]:
    """
    获取八度偏移选项

    Returns:
        dict: 选项名称到半音数量的映射
    """
    return {
        "-2 octave": -24,
        "-1 octave": -12,
        "0 (normal)": 0,
        "+1 octave": 12,
        "+2 octave": 24,
    }


# 预定义常用音阶实例
DEFAULT_SCALES = {
    "C Major": Scale("C Major", [60, 62, 64, 65, 67, 69, 71], ScaleType.C_MAJOR),
    "G Major": Scale("G Major", [55, 57, 59, 60, 62, 64, 65], ScaleType.G_MAJOR),
    "A Minor": Scale("A Minor", [45, 47, 49, 50, 52, 54, 55], ScaleType.A_MINOR),
}
