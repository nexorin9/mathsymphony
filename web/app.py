#!/usr/bin/env python3
"""
MathSymphony Web Application

使用 Flask 构建的 Web 界面，用于将数学常数转换为音乐旋律。
"""

import os
import sys
import tempfile
from flask import Flask, render_template, request, jsonify, send_file

# 添加 src 目录到 Python 路径（使用绝对导入）
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from constants import CONSTANTS_MAP
from mapper import (
    Scale,
    linear_mapping,
    modulo_mapping,
    segmented_mapping,
    exponential_mapping,
)
from composer import Note, generate_midi
from player import validate_midi_file, midi_to_mp3


# 创建 Flask 应用
app = Flask(
    __name__,
    static_folder=os.path.join(os.path.dirname(__file__), 'static'),
    template_folder=os.path.join(os.path.dirname(__file__), 'templates')
)

app.config['SECRET_KEY'] = 'mathsymphony-secret-key'


@app.route('/')
def index():
    """主页路由"""
    return render_template('index.html')


@app.route('/api/constants')
def get_constants():
    """获取可用的数学常数列表"""
    constants = []
    for name, (symbol, func) in CONSTANTS_MAP.items():
        constants.append({
            'name': name,
            'symbol': symbol
        })
    return jsonify({'constants': constants})


@app.route('/api/algorithm')
def get_algorithms():
    """获取可用的映射算法列表"""
    algorithms = [
        {'name': 'linear', 'description': '线性映射：数字按比例映射到音阶'},
        {'name': 'modulo', 'description': '模运算映射：循环使用音阶音符'},
        {'name': 'segmented', 'description': '分段映射：不同范围使用不同八度'},
        {'name': 'exponential', 'description': '指数映射：非线性分布，低数字更集中'}
    ]
    return jsonify({'algorithms': algorithms})


@app.route('/generate', methods=['POST'])
def generate_melody():
    """处理 MIDI 生成请求"""
    try:
        data = request.get_json()

        constant_name = data.get('constant', 'pi')
        digits_count = int(data.get('digits', 20))
        algorithm = data.get('algorithm', 'modulo')

        # 验证输入
        if constant_name not in CONSTANTS_MAP:
            return jsonify({'error': f'未知常数: {constant_name}'}), 400

        if digits_count < 1 or digits_count > 500:
            return jsonify({'error': '数字位数必须在 1-500 范围内'}), 400

        # 获取常数数字
        const_func = CONSTANTS_MAP[constant_name][1]
        digit_list = const_func(digits_count)

        # 映射算法映射
        algo_funcs = {
            'linear': linear_mapping,
            'modulo': modulo_mapping,
            'segmented': segmented_mapping,
            'exponential': exponential_mapping,
        }
        algo_func = algo_funcs.get(algorithm, modulo_mapping)

        # 选择音阶
        if algorithm == 'segmented':
            scale_notes = [53, 55, 57, 58, 60, 62, 64]
        elif algorithm == 'exponential':
            scale_notes = [48, 50, 52, 53, 55, 57, 59]
        else:
            scale_notes = [60, 62, 64, 65, 67, 69, 71]

        # 生成音符
        notes = []
        start_time = 0.0
        for digit in digit_list:
            pitch = algo_func(digit, type('Scale', (), {'notes': scale_notes})())
            note = Note(pitch=pitch, duration=0.5, velocity=64, start_time=start_time)
            notes.append(note)
            start_time += 0.5

        # 创建临时文件
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, f'mathsymphony_{constant_name}_{digits_count}.mid')

        # 生成 MIDI 文件
        midi_path = generate_midi(notes, output_path)

        if not validate_midi_file(midi_path):
            return jsonify({'error': 'MIDI 文件生成失败'}), 500

        return jsonify({
            'success': True,
            'midi_path': midi_path,
            'filename': os.path.basename(midi_path),
            'digits_used': len(digit_list)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/preview/<path:filename>')
def preview_midi(filename):
    """提供 MIDI 文件预览（下载）"""
    file_path = os.path.join(tempfile.gettempdir(), filename)
    if validate_midi_file(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({'error': '文件不存在'}), 404


@app.route('/play/<path:filename>')
def play_midi(filename):
    """在线播放 MIDI 文件 - 将其转换为 MP3 并返回"""
    midi_path = os.path.join(tempfile.gettempdir(), filename)

    if not validate_midi_file(midi_path):
        return jsonify({'error': 'MIDI 文件不存在'}), 404

    try:
        # 创建临时 MP3 文件路径
        mp3_filename = filename.replace('.mid', '.mp3')
        mp3_path = os.path.join(tempfile.gettempdir(), mp3_filename)

        # 将 MIDI 转换为 MP3
        success = midi_to_mp3(midi_path, mp3_path)

        if not success:
            return jsonify({'error': 'MIDI 转换为 MP3 失败'}), 500

        # 返回转换后的 MP3 文件
        return send_file(mp3_path, mimetype='audio/mpeg')

    except Exception as e:
        return jsonify({'error': f'播放失败: {str(e)}'}), 500


@app.route('/api/health')
def health_check():
    """健康检查端点"""
    return jsonify({'status': 'ok', 'message': 'MathSymphony API is running'})


if __name__ == '__main__':
    print("MathSymphony Web Application starting...")
    print("访问 http://localhost:5000 查看应用")
    app.run(debug=True, host='0.0.0.0', port=5000)
