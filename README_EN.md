# MathSymphony

Transform mathematical constants (π, e, √2, Golden Ratio, etc.) into musical melodies, exploring the cross-domain connection between mathematics and music.

Supports multiple mapping algorithms, online playback, and export functionality.

## Installation

```bash
cd math-symphony
pip install -r requirements.txt
```

## Usage

### Command Line Interface

```bash
# Generate music for the first 20 digits of π
python cli.py --constant pi --digits 20 --output pi_melody.mid

# Use G major mapping
python cli.py --constant e --digits 30 --algorithm modulo --output e_melody.mid

# Show help
python cli.py --help
```

### Web Interface

```bash
# Start Flask development server
python -m web.app

# Access http://localhost:5000 in your browser
```

## Examples

Check the `examples/` directory for sample code and generated music files.

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
