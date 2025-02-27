#!/bin/bash
if ! command -v pre-commit &> /dev/null; then
    echo "Installing pre-commit..."
    pip install pre-commit
fi
echo "Installing git hooks..."
pre-commit install -t pre-commit -t pre-push
echo "Git hooks installed successfully!"
echo "Lint checks will run on commit, and unit tests will run on push."
