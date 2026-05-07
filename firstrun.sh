#!/usr/bin/env bash
# firstrun.sh — one-time setup for Oracle on Mac / Linux
# Run once after cloning: bash firstrun.sh
set -euo pipefail

ORACLE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCS_BASE="$HOME/Documents/financials"

echo ""
echo "┌─────────────────────────────────────────┐"
echo "│          Oracle — First Run Setup        │"
echo "└─────────────────────────────────────────┘"
echo ""

# ── 1. Create output directory structure ────────────────────────────────────
echo "▸ Creating output directories under $DOCS_BASE ..."
mkdir -p "$DOCS_BASE/filings"
mkdir -p "$DOCS_BASE/financials"
mkdir -p "$DOCS_BASE/XBRLs"
echo "  ✓ $DOCS_BASE/filings"
echo "  ✓ $DOCS_BASE/financials"
echo "  ✓ $DOCS_BASE/XBRLs"
echo ""

# ── 2. Check Python version ──────────────────────────────────────────────────
echo "▸ Checking Python version ..."
PYTHON=$(command -v python3 || command -v python || echo "")
if [ -z "$PYTHON" ]; then
    echo "  ✗ Python not found. Install Python 3.11+ and re-run."
    exit 1
fi

PY_VERSION=$("$PYTHON" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PY_MAJOR=$("$PYTHON" -c "import sys; print(sys.version_info.major)")
PY_MINOR=$("$PYTHON" -c "import sys; print(sys.version_info.minor)")

if [ "$PY_MAJOR" -lt 3 ] || { [ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 11 ]; }; then
    echo "  ✗ Python $PY_VERSION found — Oracle requires Python 3.11+."
    exit 1
fi
echo "  ✓ Python $PY_VERSION"
echo ""

# ── 3. Create oracle virtual environment ────────────────────────────────────
ORACLE_VENV="$ORACLE_DIR/.venv"
echo "▸ Creating oracle virtual environment at .venv/ ..."
if [ -d "$ORACLE_VENV" ]; then
    echo "  ↩  .venv/ already exists — skipping creation"
else
    "$PYTHON" -m venv "$ORACLE_VENV"
    echo "  ✓ Created $ORACLE_VENV"
fi
echo ""

# ── 4. Install oracle dependencies ──────────────────────────────────────────
echo "▸ Installing oracle dependencies ..."
"$ORACLE_VENV/bin/pip" install --quiet --upgrade pip
"$ORACLE_VENV/bin/pip" install --quiet -r "$ORACLE_DIR/requirements.txt"
echo "  ✓ Dependencies installed"
echo ""

# ── Done ─────────────────────────────────────────────────────────────────────
echo "┌─────────────────────────────────────────┐"
echo "│            Setup complete  ✓             │"
echo "└─────────────────────────────────────────┘"
echo ""
echo "  Activate the environment before running:"
echo "    source .venv/bin/activate"
echo ""
echo "  Then run the pipeline:"
echo "    python pipeline.py --symbol RELIANCE --period 2024-2026"
echo ""
