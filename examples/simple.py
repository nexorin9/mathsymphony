#!/usr/bin/env python3
"""
MathSymphony 示例脚本

展示如何使用 Python 代码生成音乐。
"""

import os
import sys

# 添加 src 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.constants import get_pi_digits
from src.mapper import Scale, modulo_mapping, linear_mapping
from src.composer import Note, generate_midi


def simple_example():
    """简单示例：生成 π 的前 20 位音乐"""
    print("=== MathSymphony 示例 ===\n")

    # 步骤 1: 获取数字序列
    print("步骤 1: 获取 π 的前 20 位数字")
    digits = get_pi_digits(20)
    print(f"π = 3.{''.join(map(str, digits))}\n")

    # 步骤 2: 创建音阶
    print("步骤 2: 创建 C Major 音阶")
    scale = Scale("C Major", [60, 62, 64, 65, 67, 69, 71])
    print(f"音阶音符: {scale.notes}\n")

    # 步骤 3: 映射为音符
    print("步骤 3: 使用 modulo 算法映射")
    notes = []
    start_time = 0.0
    for i, digit in enumerate(digits):
        pitch = modulo_mapping(digit, scale)
        note = Note(pitch=pitch, duration=0.5, velocity=64, start_time=start_time)
        notes.append(note)
        start_time += 0.5
        print(f"  数字 {digit} -> MIDI note {pitch}")

    # 步骤 4: 生成 MIDI 文件
    output_path = os.path.join(os.path.dirname(__file__), "pi_melody.mid")
    print(f"\n步骤 4: 生成 MIDI 文件 -> {output_path}")
    midi_path = generate_midi(notes, output_path)
    print(f"MIDI 文件已创建: {os.path.exists(midi_path)}")

    return midi_path


def compare_algorithms():
    """比较不同算法的效果"""
    print("\n=== 比较不同映射算法 ===\n")

    digits = get_pi_digits(10)
    scale = Scale("C Major", [60, 62, 64, 65, 67, 69, 71])

    algorithms = {
        "linear": linear_mapping,
        "modulo": modulo_mapping,
    }

    for algo_name, algo_func in algorithms.items():
        print(f"算法: {algo_name}")
        pitches = [algo_func(d, scale) for d in digits]
        print(f"  数字序列: {digits}")
        print(f"  音符序列: {pitches}\n")


if __name__ == "__main__":
    # 运行示例
    midi_file = simple_example()
    print(f"\n生成的 MIDI 文件: {midi_file}")

    # 可选：比较不同算法
    compare_algorithms()
