find . -type f -name '*.py[co]' -delete
find . -type d -name '__pycache__' -exec rm -rf {} +
find . -type d -name '.pytest_cache' -exec rm -rf {} +
find . -type d -name 'venv' -exec rm -rf {} +