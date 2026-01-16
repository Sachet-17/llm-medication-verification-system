# Tests Directory

This directory contains test files and debugging utilities for the medication verification system.

## Test Files

### Main Tests

- **`test_run.py`** - Main test runner
  ```bash
  python tests/test_run.py
  ```

- **`test_simple.py`** - Simple FastAPI test server
  ```bash
  python tests/test_simple.py
  ```
  Starts a minimal FastAPI server to test basic functionality.

### Debugging Utilities

- **`debug_test.py`** - Debugging utilities and dependency checker
  ```bash
  python tests/debug_test.py
  ```
  Checks for missing dependencies and configuration issues.

## Running Tests

### Run all tests
```bash
cd tests
python test_run.py
```

### Run specific test
```bash
python tests/test_simple.py
```

### Check dependencies
```bash
python tests/debug_test.py
```

## Test Data

Test data files are located in:
- `../test_data/` - Test data and scripts
- `../test_images/` - Test images (handwritten prescriptions, etc.)

## Writing New Tests

When adding new tests:
1. Place test files in this `tests/` directory
2. Follow naming convention: `test_*.py`
3. Use descriptive test names
4. Include docstrings explaining what the test does
5. Update this README with documentation

## Test Coverage

Current test coverage includes:
- ✅ FastAPI basic functionality
- ✅ Dependency checking
- ⚠️ API endpoint tests (to be added)
- ⚠️ Integration tests (to be added)
- ⚠️ Unit tests for services (to be added)

## Continuous Integration

For CI/CD integration, tests should:
1. Run automatically on pull requests
2. Check for all required dependencies
3. Verify configuration files
4. Test API endpoints
5. Validate data models

