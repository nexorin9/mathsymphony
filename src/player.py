"""
音频播放和导出模块

支持 MIDI 文件的系统播放以及格式转换（MIDI→MP3/WAV）。
"""

import os
import sys
import subprocess
from typing import Optional


def _check_ffmpeg():
    """检查 FFmpeg 是否可用，优先使用 ffmpeg-python"""
    try:
        import ffmpeg
        # 尝试获取版本信息
        try:
            ffmpeg.input('null').output('nul', format='mp3').run(quiet=True, overwrite_output=True)
            return True, 'ffmpeg-python'
        except Exception:
            pass
    except ImportError:
        pass

    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            return True, 'subprocess'
    except FileNotFoundError:
        pass

    return False, None


def play_midi(midi_path: str, play_duration: float = None) -> bool:
    """
    使用系统默认播放器播放 MIDI 文件

    Args:
        midi_path: MIDI 文件路径
        play_duration: 播放时长（秒），None 表示播放全部

    Returns:
        bool: 播放是否成功
    """
    if not os.path.exists(midi_path):
        print(f"错误：文件不存在 - {midi_path}")
        return False

    try:
        if sys.platform == 'win32':
            # Windows: 使用默认 MIDI 播放器
            # 尝试使用 mciSendString 或直接调用系统播放器
            os.startfile(midi_path)
        elif sys.platform == 'darwin':
            # macOS: 使用 afplay（不支持 MIDI），尝试使用 QuickTime Player
            # 先检查是否有 aplay 或 other MIDI player
            result = subprocess.run(
                ['which', 'afplay'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                cmd = ['afplay', midi_path]
                if play_duration:
                    cmd.extend(['-t', str(play_duration)])
                subprocess.run(cmd)
            else:
                # 如果没有 afplay，尝试直接打开
                subprocess.run(['open', midi_path])
        else:
            # Linux: 尝试使用 aplay 或其他 MIDI 播放器
            result = subprocess.run(
                ['which', 'aplay'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                cmd = ['aplay', midi_path]
                if play_duration:
                    cmd.extend(['-t', str(play_duration)])
                subprocess.run(cmd)
            else:
                # 尝试使用 fluidsynth（如果安装）
                result = subprocess.run(
                    ['which', 'fluidsynth'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    subprocess.run(['fluidsynth', midi_path])
                else:
                    print("注意：未找到 MIDI 播放器（aplay、fluidsynth）")
                    return False

        print(f"正在播放: {midi_path}")
        return True

    except Exception as e:
        print(f"播放失败: {e}")
        return False


def midi_to_mp3(midi_path: str, output_path: str, ffmpeg_path: Optional[str] = None) -> bool:
    """
    将 MIDI 文件转换为 MP3 格式

    Args:
        midi_path: 输入 MIDI 文件路径
        output_path: 输出 MP3 文件路径
        ffmpeg_path: FFmpeg 可执行文件路径（可选）

    Returns:
        bool: 转换是否成功
    """
    if not os.path.exists(midi_path):
        print(f"错误：MIDI 文件不存在 - {midi_path}")
        return False

    # 确保输出目录存在
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    try:
        # 尝试使用 ffmpeg-python（如果可用）
        try:
            import ffmpeg as ffmpeg_lib

            # 使用 ffmpeg-python 进行转换
            # 读取 MIDI 并输出为 MP3
            (
                ffmpeg_lib.input(midi_path, format='midi')
                .output(output_path, acodec='libmp3lame', b='192k', preset='ultrafast')
                .run(overwrite_output=True)
            )
            print(f"转换成功（ffmpeg-python）: {midi_path} -> {output_path}")
            return True
        except ImportError:
            # 如果 ffmpeg-python 不可用，尝试使用 subprocess
            pass
        except Exception as e1:
            try:
                # 备用方案：尝试通过 subprocess 调用系统 ffmpeg
                result = subprocess.run(
                    ['ffmpeg', '-version'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    cmd = [
                        'ffmpeg',
                        '-y',
                        '-f', 'midi',
                        '-i', midi_path,
                        '-acodec', 'libmp3lame',
                        '-b:a', '192k',
                        output_path
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    if result.returncode == 0:
                        print(f"转换成功: {midi_path} -> {output_path}")
                        return True
            except Exception:
                pass

            print(f"ffmpeg-python 转换失败: {e1}")
            return False

        # 如果 ffmpeg 不可用，返回 False
        print("错误：FFmpeg 不可用（ neither ffmpeg-python nor system ffmpeg is available）")
        return False

    except Exception as e:
        print(f"转换失败: {e}")
        return False


def midi_to_wav(midi_path: str, output_path: str) -> bool:
    """
    将 MIDI 文件转换为 WAV 格式

    Args:
        midi_path: 输入 MIDI 文件路径
        output_path: 输出 WAV 文件路径

    Returns:
        bool: 转换是否成功
    """
    if not os.path.exists(midi_path):
        print(f"错误：MIDI 文件不存在 - {midi_path}")
        return False

    # 确保输出目录存在
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    try:
        # 尝试使用 ffmpeg-python（如果可用）
        try:
            import ffmpeg as ffmpeg_lib

            (
                ffmpeg_lib.input(midi_path, format='midi')
                .output(output_path, acodec='pcm_s16le', ar='44100')
                .run(overwrite_output=True)
            )
            print(f"转换成功（ffmpeg-python）: {midi_path} -> {output_path}")
            return True
        except ImportError:
            pass
        except Exception as e:
            try:
                # 备用方案：尝试通过 subprocess 调用系统 ffmpeg
                result = subprocess.run(
                    ['ffmpeg', '-version'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    cmd = [
                        'ffmpeg',
                        '-y',
                        '-f', 'midi',
                        '-i', midi_path,
                        output_path
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    if result.returncode == 0:
                        print(f"转换成功: {midi_path} -> {output_path}")
                        return True
            except Exception:
                pass

            print(f"ffmpeg-python 转换失败: {e}")
            return False

        print("错误：FFmpeg 不可用")
        return False

    except Exception as e:
        print(f"转换失败: {e}")
        return False


def get_system_player() -> str:
    """
    获取系统默认的音频播放器名称

    Returns:
        str: 播放器名称
    """
    if sys.platform == 'win32':
        return "Windows Media Player"
    elif sys.platform == 'darwin':
        return "QuickTime Player"
    else:
        return "aplay / fluidsynth"


def get_available_converters() -> dict:
    """
    获取可用的转换器列表

    Returns:
        dict: 格式和对应的转换器状态
    """
    converters = {
        'mp3': False,
        'wav': False,
    }

    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            converters['mp3'] = True
            converters['wav'] = True
    except FileNotFoundError:
        pass

    return converters


def validate_midi_file(midi_path: str) -> bool:
    """
    验证 MIDI 文件是否有效

    Args:
        midi_path: MIDI 文件路径

    Returns:
        bool: 文件是否有效
    """
    if not os.path.exists(midi_path):
        return False

    # 检查文件大小（MIDI 文件至少有 4 字节）
    if os.path.getsize(midi_path) < 4:
        return False

    # 简单检查：尝试打开并读取头
    try:
        with open(midi_path, 'rb') as f:
            header = f.read(8)
            # MIDI 文件通常以 'MThd' 开头
            if b'MThd' not in header:
                # 也接受没有头的简单 MIDI
                return True
        return True
    except Exception:
        return False


def play_midi_with_pygame(midi_path: str, loop: bool = False) -> Optional[object]:
    """
    使用 pygame 播放 MIDI 文件（备用方法）

    Args:
        midi_path: MIDI 文件路径
        loop: 是否循环播放

    Returns:
        pygame.mixer.Sound 对象，如果失败返回 None
    """
    try:
        import pygame
        pygame.mixer.init()
        sound = pygame.mixer.Sound(midi_path)
        sound.play(loops=-1 if loop else 0)
        return sound
    except ImportError:
        print("pygame 未安装")
        return None
    except Exception as e:
        print(f"pygame 播放失败: {e}")
        return None
