# MathSymphony 使用文档

## 目录
- [安装](#安装)
- [命令行使用](#命令行使用)
- [Web 界面使用](#web-界面使用)
- [映射算法说明](#映射算法说明)
- [API 文档](#api-文档)
- [高级用法](#高级用法)

## 安装

```bash
cd math-symphony
pip install -r requirements.txt
```

### 依赖项
- `pydub>=0.25.0` - 音频处理
- `mido>=1.2.0` - MIDI 文件处理
- `numpy>=1.20.0` - 数值计算
- `flask>=2.0.0` - Web 服务器

### 可选依赖（用于音频转换）
```bash
pip install pydub-ffmpeg
```

## 命令行使用

### 基本用法

```bash
# 生成 π 的前 20 位数字对应的音乐
python cli.py --constant pi --digits 20 --output pi_melody.mid

# 使用 G 大调映射
python cli.py -c e -d 30 -a modulo -o e_melody.mid
```

### 参数说明

| 参数 | 简写 | 说明 | 示例 |
|------|------|------|------|
| `--constant` | `-c` | 数学常数名称 | `pi`, `e`, `sqrt2`, `phi`, `tau` |
| `--digits` | `-d` | 数字位数（1-500） | `20`, `50`, `100` |
| `--algorithm` | `-a` | 映射算法 | `linear`, `modulo`, `segmented`, `exponential` |
| `--output` | `-o` | 输出文件路径 | `output.mid`, `./music/song.mid` |
| `--version` | `-v` | 显示版本信息 | - |

### 支持的常数

- `pi` (π) - 圆周率
- `e` - 自然对数
- `sqrt2` (√2) - 根号2
- `phi` (Φ) - 黄金分割
- `tau` (τ) - 圆常数(2π)

### 支持的算法

详见 [映射算法说明](#映射算法说明)

## Web 界面使用

### 启动服务器

```bash
cd math-symphony
python web/app.py
```

访问 http://localhost:5000 即可使用 Web 界面。

### Web 界面功能

1. **选择数学常数** - 从下拉菜单中选择要转换的常数
2. **设置数字位数** - 输入需要生成音符的数量（建议 20-100）
3. **选择映射算法** - 选择不同的算法获得不同的音乐风格
4. **调节速度** - 设置 BPM（每分钟节拍数），范围 40-240

### 在线播放

生成 MIDI 文件后，Web 界面提供：
- 下载 MIDI 文件
- 直接在线试听（需要浏览器支持 MIDI 播放）

## 映射算法说明

### Linear（线性映射）
将数字 0-9 按比例线性映射到音阶的音符范围。

```
数字:  0 → 最低音符
       9 → 最高音符
中间值按比例分配
```

**特点**: 音频变化平滑，适合表现数字的连续性

### Modulo（模运算映射）
使用 `digit % len(scale_notes)` 选择音符，实现循环效果。

```
数字:  0 → scale[0]
       1 → scale[1]
       ...
       7 → scale[0] (循环)
```

**特点**: 音乐重复性强，有规律感

### Segmented（分段映射）
根据数字范围映射到不同八度：
- 0-3: 底层八度（低音）
- 4-6: 中间八度
- 7-9: 高层八度（高音）

**特点**: 音域变化丰富，有层次感

### Exponential（指数映射）
使用平方函数进行非线性映射，低音区更密集。

```
ratio = (digit / 9.0)²
```

**特点**: 低数字时音符变化慢，高数字时变化快

## API 文档

### Web API 端点

#### GET `/api/constants`
获取可用的数学常数列表。

```json
{
  "constants": [
    {"name": "pi", "symbol": "π"},
    {"name": "e", "symbol": "e"},
    ...
  ]
}
```

#### GET `/api/algorithm`
获取可用的映射算法列表。

```json
{
  "algorithms": [
    {"name": "linear", "description": "线性映射：数字按比例映射到音阶"},
    {"name": "modulo", "description": "模运算映射：循环使用音阶音符"},
    ...
  ]
}
```

#### POST `/generate`
处理 MIDI 生成请求。

**Request Body:**
```json
{
  "constant": "pi",
  "digits": 20,
  "algorithm": "modulo"
}
```

**Response:**
```json
{
  "success": true,
  "midi_path": "/tmp/mathsymphony_pi_20.mid",
  "filename": "mathsymphony_pi_20.mid",
  "digits_used": 20
}
```

#### GET `/play/<filename>`
在线播放 MIDI 文件（转换为 MP3）。

#### GET `/preview/<filename>`
下载 MIDI 文件。

## 高级用法

### 使用 Python 代码生成音乐

```python
from src.constants import get_pi_digits
from src.mapper import Scale, modulo_mapping
from src.composer import Note, generate_midi

# 获取数字序列
digits = get_pi_digits(20)

# 创建音阶
scale = Scale("C Major", [60, 62, 64, 65, 67, 69, 71])

# 映射为音符
notes = []
start_time = 0.0
for digit in digits:
    pitch = modulo_mapping(digit, scale)
    note = Note(pitch=pitch, duration=0.5, velocity=64, start_time=start_time)
    notes.append(note)
    start_time += 0.5

# 生成 MIDI 文件
midi_path = generate_midi(notes, "output.mid")
print(f"MIDI saved to: {midi_path}")
```

### 使用不同音阶

```python
from src.mapper import Scale, linear_mapping

# 自定义音阶（C大调高八度）
scale_high = Scale("C Major High", [72, 74, 76, 77, 79, 81, 83])

# 自定义音阶（C大调低八度）
scale_low = Scale("C Major Low", [48, 50, 52, 53, 55, 57, 59])
```

### 批量生成

```python
import os
from src.constants import CONSTANTS_MAP
from cli import generate_melody

output_dir = "./outputs"
os.makedirs(output_dir, exist_ok=True)

for constant_name in ['pi', 'e', 'sqrt2']:
    digits = get_constant_digits(constant_name, 30)
    notes = generate_melody(digits, 'modulo')

    output_path = os.path.join(output_dir, f"{constant_name}_melody.mid")
    # ... 使用 composer 模块导出
```

## 故障排除

### 常见问题

**Q: 提示 "mido library is required"**
A: 运行 `pip install mido` 安装依赖。

**Q: MIDI 文件无法播放**
A: 确保使用支持 MIDI 格式的播放器，如 VLC、Adobe Flash（已淘汰）或专业 DAW 软件。

**Q: Web 界面无法在线播放**
A: 需要安装 FFmpeg 并配置环境变量，或直接下载 MIDI 文件后使用本地播放器。

### 错误代码

| 错误信息 | 原因 | 解决方法 |
|----------|------|----------|
| "未知常数" | constant 参数错误 | 使用支持的常数名称 |
| "数字位数必须大于 0" | digits 参数无效 | 输入正整数 |
| "MIDI 文件生成失败" | 文件写入问题 | 检查输出目录权限 |

## 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](../buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x7XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
