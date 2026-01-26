# Contributing

Thank you for your interest in contributing to Pulse Workflow MCP Server!

## Development Setup

```bash
# Clone the repository
git clone https://github.com/Pulse-Intelligence/pulse-workflow-mcp.git
cd pulse-workflow-mcp

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows

# Install with dev dependencies
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest -v
```

## Code Style

This project uses [ruff](https://github.com/astral-sh/ruff) for linting and formatting:

```bash
# Check for issues
ruff check .

# Format code
ruff format .
```

## Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes with clear, descriptive commits
3. Ensure all tests pass and linting is clean
4. Update documentation if needed
5. Submit a pull request with a clear description

## Commit Messages

Use clear, descriptive commit messages:

- `fix: correct node position calculation`
- `feat: add batch node creation tool`
- `docs: update README with new examples`
- `refactor: simplify edge creation logic`

## Questions?

Open an issue for questions or discussion about potential changes.
