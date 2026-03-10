# MathSymphony

将数学常数（π, e, √2, 黄金分割等）转化为音乐旋律，探索数学与音乐的跨领域联系。

支持多种映射算法、在线播放和导出功能。

## 安装

```bash
cd math-symphony
pip install -r requirements.txt
```

## 使用方法

### 命令行方式

```bash
# 生成 π 的前 20 位数字对应的音乐
python cli.py --constant pi --digits 20 --output pi_melody.mid

# 使用 G 大调映射
python cli.py --constant e --digits 30 --algorithm modulo --output e_melody.mid

# 查看帮助
python cli.py --help
```

### Web 界面方式

```bash
# 启动 Flask 开发服务器
python -m web.app

# 在浏览器中访问 http://localhost:5000
```

## 示例

查看 `examples/` 目录获取示例代码和生成的音乐文件。

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x7XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
