# Unit Tests

This directory contains unit tests for the AI Assistant project.

## Structure

- `services/`: Tests for service modules
  - `test_file.py`: Tests for file processing service
  - `test_ai.py`: Tests for AI interaction service
- `gateways/`: Tests for gateway modules
  - `test_ai.py`: Tests for AI WebSocket gateway
- `utils/`: Tests for utility modules
  - `test_google.py`: Tests for Google Services utility
  - `test_i18n.py`: Tests for internationalization utility
  - `test_logger.py`: Tests for logging utility
  - `test_redis.py`: Tests for Redis connection utility
  - `test_websocket.py`: Tests for WebSocket management utility
- `README.md`: This file
- `run_tests.py`: Script to run all tests

## Running Tests

We can run all tests using the provided script:

```bash
python tests/run_tests.py
```

Or run individual test file by ie:

```bash
python -m unittest tests.services.test_file_name
```

## Test Coverage

The tests cover the following functionalities:

### Gateway Tests

- **AI Gateway**: WebSocket endpoint handling, context management, and message routing

### Service Tests

- **File Service**: File processing, format handling, and error management
- **AI Service**: Context generation, conversation handling, and model interactions

### Utility Tests

- **Google Services**: Authentication and Drive service creation
- **Internationalization**: Translation functionality
- **Logger**: Configuration verification
- **Redis Manager**: Connection management and client operations
- **WebSocket Manager**: Connection handling and messaging
