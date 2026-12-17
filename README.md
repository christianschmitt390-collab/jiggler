# jiggler

Keep your system awake by simulating subtle mouse movements.

## Install

```bash
pip install -e .
```

## Usage

```bash
# Default: jiggle every 60 seconds with a 1-pixel circular motion
jiggler

# Custom interval and distance
jiggler --interval 30 --distance 2 --verbose

# Available patterns: circle, random, linear
jiggler --pattern random --interval 120
```

### Options

| Flag              | Description                        | Default |
|-------------------|------------------------------------|---------|
| `-i, --interval`  | Seconds between jiggles            | 60      |
| `-d, --distance`  | Pixel distance to move the cursor  | 1       |
| `-p, --pattern`   | Movement pattern (circle/random/linear) | circle |
| `-v, --verbose`   | Print each jiggle to stdout        | false   |

## Development

```bash
# Run tests
pytest

# Type check
mypy src/jiggler
```

## License

MIT
