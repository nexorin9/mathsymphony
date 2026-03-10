#!/usr/bin/env python3
"""
MathSymphony CLI 命令行工具

使用示例：
    python cli.py --constant pi --digits 20 --output output.mid
    python cli.py -c e -d 15 -a modulo -o e_song.mid
"""

import argparse
import os
import sys
from typing import Optional


# 添加 src 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from constants import (
    get_pi_digits,
    get_e_digits,
    get_sqrt2_digits,
    get_golden_ratio_digits,
    get_tau_digits,
    CONSTANTS_MAP,
)
from mapper import (
    Scale,
    linear_mapping,
    modulo_mapping,
    segmented_mapping,
    exponential_mapping,
)


# 映射算法映射
ALGORITHMS = {
    'linear': linear_mapping,
    'modulo': modulo_mapping,
    'segmented': segmented_mapping,
    'exponential': exponential_mapping,
}

# 默认配置
DEFAULT_DIGITS = 20
DEFAULT_ALGORITHM = 'modulo'
DEFAULT_OUTPUT = 'output.mid'


def get_constant_digits(constant_name: str, n: int) -> list[int]:
    """
    获取指定数学常数的数字序列

    Args:
        constant_name: 常数名称 ('pi', 'e', 'sqrt2', 'phi', 'tau')
        n: 需要的数字位数

    Returns:
        list[int]: 数字列表
    """
    if constant_name not in CONSTANTS_MAP:
        raise ValueError(f"未知常数: {constant_name}")

    const_func = CONSTANTS_MAP[constant_name][1]
    return const_func(n)


def select_scale(algorithm: str) -> Scale:
    """
    根据算法选择合适的音阶

    Args:
        algorithm: 映射算法名称

    Returns:
        Scale: 选中的音阶
    """
    # 不同的算法可以选择不同的音阶
    if algorithm == 'segmented':
        # 分段映射适合中等范围的音符
        return Scale("C Major (Segmented)", [53, 55, 57, 58, 60, 62, 64])
    elif algorithm == 'exponential':
        # 指数映射需要更宽的范围
        return Scale("C Major (Exponential)", [48, 50, 52, 53, 55, 57, 59])
    else:
        # 默认音阶
        return Scale("C Major", [60, 62, 64, 65, 67, 69, 71])


def generate_melody(
    digits: list[int],
    algorithm: str = 'modulo',
) -> list:
    """
    将数字序列转换为音符序列

    Args:
        digits: 数字列表
        algorithm: 映射算法

    Returns:
        list: 生成的音符列表（可以用于 MIDI 生成）
    """
    scale = select_scale(algorithm)
    algo_func = ALGORITHMS.get(algorithm, modulo_mapping)

    notes = []
    start_time = 0.0
    for digit in digits:
        pitch = algo_func(digit, scale)
        note = {
            'pitch': pitch,
            'duration': 0.5,
            'velocity': 64,
            'start_time': start_time,
        }
        notes.append(note)
        start_time += 0.5

    return notes


def main() -> int:
    """
    CLI 主函数

    Returns:
        int: 成功返回 0，失败返回非零值
    """
    parser = argparse.ArgumentParser(
        prog='mathsymphony',
        description='将数学常数转化为音乐旋律',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python cli.py --constant pi --digits 20 --output output.mid
  python cli.py -c e -d 15 -a modulo -o e_song.mid
  python cli.py --constant phi --digits 30 --algorithm linear

支持的常数: pi, e, sqrt2, phi, tau
支持的算法: linear, modulo, segmented, exponential
        """
    )

    parser.add_argument(
        '-c', '--constant',
        choices=['pi', 'e', 'sqrt2', 'phi', 'tau'],
        help='数学常数名称'
    )
    parser.add_argument(
        '-d', '--digits',
        type=int,
        default=DEFAULT_DIGITS,
        help=f'数字位数（默认: {DEFAULT_DIGITS}）'
    )
    parser.add_argument(
        '-a', '--algorithm',
        choices=['linear', 'modulo', 'segmented', 'exponential'],
        default=DEFAULT_ALGORITHM,
        help=f'映射算法（默认: {DEFAULT_ALGORITHM}）'
    )
    parser.add_argument(
        '-o', '--output',
        default=DEFAULT_OUTPUT,
        help=f'输出文件路径（默认: {DEFAULT_OUTPUT}）'
    )
    parser.add_argument(
        '-v', '--version',
        action='store_true',
        help='显示版本信息'
    )

    args = parser.parse_args()

    # 显示版本（在解析参数之前）
    if args.version or (len(sys.argv) == 2 and sys.argv[1] in ['-v', '--version']):
        print("MathSymphony CLI v1.0.0")
        return 0

    # 检查是否提供了常数参数
    if not getattr(args, 'constant', None):
        parser.print_help()
        print("\n错误：必须提供 -c/--constant 参数指定数学常数")
        return 1

    # 验证数字位数
    if args.digits < 1:
        print(f"错误：数字位数必须大于 0，收到: {args.digits}")
        return 1

    if args.digits > 500:
        print(f"警告：数字位数过大 ({args.digits})，可能影响性能")
        print("建议使用较小的位数（如 20-100）")

    try:
        # 获取常数数字
        print(f"正在获取 {args.constant} 的前 {args.digits} 位数字...")
        digits = get_constant_digits(args.constant, args.digits)

        # 显示前几位数字
        display_count = min(10, len(digits))
        display_str = ''.join(map(str, digits[:display_count]))
        print(f"{args.constant} 的前 {display_count} 位: 0.{display_str}")

        # 生成旋律
        print(f"使用算法 '{args.algorithm}' 生成旋律...")
        notes = generate_melody(digits, args.algorithm)
        print(f"生成了 {len(notes)} 个音符")

        # 导出 MIDI 文件
        output_path = os.path.abspath(args.output)
        output_dir = os.path.dirname(output_path)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # 使用 composer 模块导出
        from composer import Note, generate_midi

        note_objects = [Note(**n) for n in notes]
        midi_path = generate_midi(note_objects, output_path)

        print(f"MIDI 文件已生成: {midi_path}")

        # 尝试播放
        from player import play_midi, validate_midi_file

        if validate_midi_file(midi_path):
            print("正在尝试播放...")
            play_midi(midi_path)
        else:
            print("警告：无法验证生成的 MIDI 文件")

        return 0

    except ValueError as e:
        print(f"错误: {e}")
        return 1
    except ImportError as e:
        print(f"依赖缺失: {e}")
        return 1
    except Exception as e:
        print(f"未预期的错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
