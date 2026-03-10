"""
输入验证模块

提供统一的输入验证功能，确保用户输入符合要求。
"""

from typing import Dict, List, Optional, Tuple


def validate_digit(digit: int) -> bool:
    """
    验证数字是否在 MIDI 范围内 (0-127)

    Args:
        digit: 待验证的数字

    Returns:
        bool: 是否有效
    """
    return 0 <= digit <= 127


def validate_duration(duration: float) -> bool:
    """
    验证音符时长是否合理

    Args:
        duration: 时长（四分音符为单位）

    Returns:
        bool: 是否有效
    """
    return duration > 0 and duration <= 8.0


def validate_velocity(velocity: int) -> bool:
    """
    验证音量是否在 MIDI 范围内 (0-127)

    Args:
        velocity: 音量值

    Returns:
        bool: 是否有效
    """
    return 0 <= velocity <= 127


def validate_octave(octave: int) -> bool:
    """
    验证八度编号是否合理 (0-10)

    Args:
        octave: 八度编号

    Returns:
        bool: 是否有效
    """
    return 0 <= octave <= 10


class InputValidator:
    """统一的输入验证器"""

    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def validate_midi_note(self, note_dict: Dict) -> Tuple[bool, Optional[str]]:
        """
        验证音符字典是否有效

        Args:
            note_dict: 包含 pitch, duration, velocity 的字典

        Returns:
            Tuple: (是否有效, 错误消息)
        """
        required_fields = ['pitch', 'duration', 'velocity']
        for field in required_fields:
            if field not in note_dict:
                return False, f"缺少必需字段: {field}"

        pitch = note_dict.get('pitch')
        duration = note_dict.get('duration', 0)
        velocity = note_dict.get('velocity', 0)

        if not isinstance(pitch, int):
            return False, "pitch 必须是整数"
        if not validate_digit(pitch):
            return False, f"pitch 超出 MIDI 范围 (0-127): {pitch}"
        if not isinstance(duration, (int, float)) or duration <= 0:
            return False, "duration 必须是正数"
        if not isinstance(velocity, int) or not validate_velocity(velocity):
            return False, f"velocity 超出范围 (0-127): {velocity}"

        return True, None

    def validate_digits_input(self, digits: List[int], max_length: int = 500) -> Tuple[bool, Optional[str]]:
        """
        验证数字序列输入

        Args:
            digits: 数字列表
            max_length: 最大长度限制

        Returns:
            Tuple: (是否有效, 错误消息)
        """
        if not isinstance(digits, list):
            return False, "digits 必须是列表"

        if len(digits) > max_length:
            self.warnings.append(f"数字数量 ({len(digits)}) 超过建议最大值 ({max_length})")

        for i, digit in enumerate(digits):
            if not isinstance(digit, int):
                return False, f"第 {i} 个元素不是整数: {digit}"
            if not validate_digit(digit):
                self.warnings.append(f"第 {i} 个数字超出 MIDI 范围 (0-127): {digit}")

        return True, None

    def validate_constant_name(self, name: str) -> Tuple[bool, Optional[str]]:
        """
        验证常数名称是否有效

        Args:
            name: 常数名称

        Returns:
            Tuple: (是否有效, 错误消息)
        """
        valid_constants = ['pi', 'e', 'sqrt2', 'phi', 'tau']
        if not isinstance(name, str):
            return False, "常数名称必须是字符串"

        if name.lower() not in valid_constants:
            return False, f"未知常数: {name}。有效选项: {', '.join(valid_constants)}"

        return True, None

    def validate_algorithm(self, algorithm: str) -> Tuple[bool, Optional[str]]:
        """
        验证映射算法是否有效

        Args:
            algorithm: 算法名称

        Returns:
            Tuple: (是否有效, 错误消息)
        """
        valid_algorithms = ['linear', 'modulo', 'segmented', 'exponential']
        if not isinstance(algorithm, str):
            return False, "算法名称必须是字符串"

        if algorithm.lower() not in valid_algorithms:
            return False, f"未知算法: {algorithm}。有效选项: {', '.join(valid_algorithms)}"

        return True, None

    def validate_digits_count(self, count: int, min_val: int = 1, max_val: int = 500) -> Tuple[bool, Optional[str]]:
        """
        验证数字位数是否在有效范围内

        Args:
            count: 数字位数
            min_val: 最小值
            max_val: 最大值

        Returns:
            Tuple: (是否有效, 错误消息)
        """
        if not isinstance(count, int):
            return False, "数字位数必须是整数"

        if count < min_val:
            return False, f"数字位数不能小于 {min_val}"

        if count > max_val:
            self.warnings.append(f"数字位数 ({count}) 很大，可能影响性能")
            # 不返回错误，只给出警告

        return True, None

    def validate_tempo(self, tempo: int) -> Tuple[bool, Optional[str]]:
        """
        验证 BPM 速度是否合理

        Args:
            tempo: BPM 值

        Returns:
            Tuple: (是否有效, 错误消息)
        """
        if not isinstance(tempo, (int, float)):
            return False, "BPM 必须是数字"

        if tempo < 40:
            return False, "BPM 太慢，建议至少 40"
        if tempo > 240:
            self.warnings.append("BPM 很快，可能导致音符过于密集")

        return True, None

    def clear(self):
        """清空所有错误和警告"""
        self.errors = []
        self.warnings = []

    def get_errors(self) -> List[str]:
        """获取所有错误消息"""
        return self.errors.copy()

    def get_warnings(self) -> List[str]:
        """获取所有警告消息"""
        return self.warnings.copy()


# 全局验证器实例
validator = InputValidator()


def validate_input(**kwargs) -> Dict:
    """
    统一的输入验证函数

    Args:
        **kwargs: 待验证的参数

    Returns:
        dict: 验证结果，包含 is_valid, errors, warnings
    """
    validator.clear()

    # 根据不同的参数组合进行验证
    if 'digits' in kwargs:
        valid, msg = validator.validate_digits_input(kwargs['digits'])
        if not valid:
            validator.errors.append(msg)

    if 'constant_name' in kwargs:
        valid, msg = validator.validate_constant_name(kwargs['constant_name'])
        if not valid:
            validator.errors.append(msg)

    if 'algorithm' in kwargs:
        valid, msg = validator.validate_algorithm(kwargs['algorithm'])
        if not valid:
            validator.errors.append(msg)

    if 'count' in kwargs:
        valid, msg = validator.validate_digits_count(kwargs['count'])
        if not valid:
            validator.errors.append(msg)

    return {
        'is_valid': len(validator.errors) == 0,
        'errors': validator.get_errors(),
        'warnings': validator.get_warnings()
    }
