# Sentence Autocomplete System

High-performance sentence completion with intelligent search and fuzzy matching.

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🚀 Quick Start

```bash
# Install dependencies
make install
# Or on Windows: make.bat install

# Run the CLI
make run-cli
# Or on Windows: make.bat run-cli

# Or start the API server for web integration
make run-server
# Or on Windows: make.bat run-server
```

Start typing to see intelligent suggestions based on your text corpus!

---

## Features

- **Sub-millisecond Search** - 0.2-15ms first query, 0.0003ms cached
- **Fuzzy Matching** - Levenshtein distance with position-aware penalties
- **Multi-Word Queries** - Intersection + union strategy
- **Smart Caching** - Three-layer caching (query, score, completer)
- **CLI Interface** - Interactive terminal with live suggestions
- **React Component** - Drop-in component for web apps
- **REST API** - Flask server for any frontend framework

---

## Usage

### Makefile Commands

For easy project management, use the included Makefile (or `make.bat` on Windows):

```bash
make help              # Show all available commands
make install           # Install all dependencies
make test              # Run all tests
make test-coverage     # Run tests with coverage report
make clean             # Remove cache and temporary files
make build-exe         # Build standalone executable
make run-cli           # Run CLI interface (default: DATA=./Data)
make run-server        # Run web API server (default: DATA=./Data)
make deploy            # Clean, install, and test
```

**Custom Data Directory:**

You can specify a custom data directory:

```bash
# Linux/Mac
make run-cli DATA=./my-data
make run-server DATA=./my-data

# Windows
set DATA=.\my-data && make.bat run-cli
set DATA=.\my-data && make.bat run-server
```

### CLI Mode

```bash
make run-cli
# Or directly: python cli.py --data ./Data [--debug]
```

Options:

- `--data` - Path to directory with `.txt` files (required)
- `--debug` - Enable debug logging

### React Component

Start the API server:

```bash
make run-server
# Or directly: python react-component/api_server.py --data ./Data
```

See [react-component/README.md](react-component/README.md) for integration details.

---

## Performance

| Query Type | First Call | Cached   | Speedup when cached |
| ---------- | ---------- | -------- | ------------------- |
| 1-word     | 0.65ms     | 0.0007ms | 929x                |
| 3-word     | 1.05ms     | 0.0007ms | 1,500x              |
| 7-word     | 0.20ms     | 0.0005ms | 400x                |

Key optimizations:

- LRU caching for queries and scores
- Persistent completer caching via pickle
- Early termination and union candidate limiting

---

## Retrieval Approach

This project implements a **traditional Information Retrieval (IR)** system.

### Traditional IR

- Trie-based search with Levenshtein distance
- Deterministic results - same query always returns same matches
- Pure algorithmic matching without machine learning
- Sub-millisecond responses

**Flow:**

```
Query → Index Lookup → Fuzzy Match → Rank by Distance → Return Matches
```

---

## Architecture

### Data Flow

```
User Input → Tree Search → Set Operations → Order Check → Scoring → Top 5 Results
```

### How It Works

1. **Indexing Phase**: Parse text files, build character-level trie, store sentence metadata
2. **Search Strategy**: Find sentences with all query words (intersection), include partial matches (union), verify word order
3. **Scoring**: Rank by Levenshtein distance with position-aware penalties
4. **Caching**: Three-layer caching (query, score, completer) for performance

---

## Development

### Run Tests

```bash
make test                       # All tests
make test-coverage             # With coverage report
# Or directly:
pytest -v                      # Verbose output
```

### Build Executable

```bash
make build-exe
# Creates standalone .exe in dist/ folder
```

### Debug Mode

```bash
python cli.py --data ./Data --debug
# Logs will be created in logs/app.log
```

### Clean Project

```bash
make clean
# Removes cache files, logs, and temporary files
```

---

## Technical Details

**Requirements:**

- Python 3.7+
- Dependencies: `levenshtein`, `prompt_toolkit`, `pytest`, `flask` (optional)

**Limitations:**

- Text files only (`.txt` extension)
- Case-insensitive matching
- English language optimized

---

## License

MIT License - see [LICENSE](LICENSE) file
