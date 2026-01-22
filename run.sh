#!/bin/bash
# Matter Scanner Runner - Activates venv and runs the scanner

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"
SCANNER_SCRIPT="$SCRIPT_DIR/matter_scanner.py"
REQUIREMENTS_FILE="$SCRIPT_DIR/requirements.txt"

# Check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv "$VENV_DIR"
fi

# Activate venv
source "$VENV_DIR/bin/activate"

# Check if requirements are installed
NEEDS_INSTALL=false

# Check if pip freeze matches requirements
while IFS= read -r requirement; do
    # Skip empty lines and comments
    [[ -z "$requirement" || "$requirement" =~ ^#.* ]] && continue
    
    # Extract package name (before any version specifier)
    package_name=$(echo "$requirement" | sed 's/[>=<~!].*//' | xargs)
    
    if ! pip show "$package_name" &> /dev/null; then
        NEEDS_INSTALL=true
        break
    fi
done < "$REQUIREMENTS_FILE"

# Install dependencies if needed
if [ "$NEEDS_INSTALL" = true ]; then
    echo "Installing missing dependencies..."
    pip install --upgrade pip
    pip install -r "$REQUIREMENTS_FILE"
fi

# Run the scanner with all passed arguments
python3 "$SCANNER_SCRIPT" "$@"

# Deactivate venv
deactivate
