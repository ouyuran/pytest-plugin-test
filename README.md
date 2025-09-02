# Pytest Case Logger Plugin

A pytest plugin that logs test cases, fixtures, and configurable function calls with start/end messages.

## Features

- **Test Case Logging**: Prints start/end messages for each test case
- **Fixture Logging**: Logs fixture setup and teardown with scope information  
- **Function Patching**: Configurable logging for any function calls
- **Environment Variable Configuration**: Easy setup via `PYTEST_PATCH_FUNCTIONS`

## Files Created

- `pytest_case_logger.py` - The main plugin implementation
- `pyproject.toml` - UV/modern Python project configuration  
- `test_example.py` - Test file with two test cases to verify the plugin
- `another_module.py` - Additional module for testing function patching

## Prerequisites

Install [uv](https://docs.astral.sh/uv/) if you haven't already:
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
# or
pip install uv
```

## Usage

### Basic Usage

Run tests without any configuration to see basic test and fixture logging:
```bash
uv run pytest test_example.py -v -s
```

### Function Patching Configuration

Configure which functions to monitor using the `PYTEST_PATCH_FUNCTIONS` environment variable:

#### 1. Default Behavior (no environment variable)
```bash
uv run pytest test_example.py -v -s
```
Automatically patches `test_example.do_something` if it exists.

#### 2. Single Function Configuration  
```bash
PYTEST_PATCH_FUNCTIONS="test_example.do_something" uv run pytest test_example.py -v -s
```

#### 3. Multiple Functions Configuration (comma-separated)
```bash
PYTEST_PATCH_FUNCTIONS="test_example.do_something,another_module.another_function" uv run pytest test_example.py -v -s
```

#### 4. No Function Patching
```bash
PYTEST_PATCH_FUNCTIONS="" uv run pytest test_example.py -v -s
```

```bash
PYTEST_PATCH_FUNCTIONS="test_example.do_something,submodule_b.target_function,another_module.another_function" uv run pytest test_example.py -v -s
```

No additional installation needed - uv will automatically manage dependencies!

## Expected Output Examples

### Basic Test and Fixture Logging
```
test_first_case start
session_fixture (fixture, scope=session) start
  [session_fixture setup]
case_fixture (fixture, scope=function) start
test_first_case call
PASSEDtest_first_case end
case_fixture (fixture, scope=function) end
```

### With Function Patching
```
test_first_case start
session_fixture (fixture, scope=session) start
  [session_fixture setup]
case_fixture (fixture, scope=function) start
test_first_case call
do_something start==================
do_something end====================
PASSEDtest_first_case end
```

### Multiple Function Patching
```
Patched function: test_example.do_something
Patched function: another_module.another_function

test_second_case start
case_fixture (fixture, scope=function) start
test_second_case call
do_something start==================
do_something end====================
another_function start==================
  [another_function logic]
another_function end====================
PASSEDtest_second_case end
```

## Plugin Details

The plugin uses several pytest hooks:
- `pytest_runtest_setup()` - Logs "{case_name} start" before each test
- `pytest_runtest_teardown()` - Logs "{case_name} end" after each test  
- `pytest_runtest_call()` - Logs "{case_name} call" during test execution
- `pytest_fixture_setup()` - Logs fixture setup with scope information
- `pytest_fixture_post_finalizer()` - Logs fixture teardown
- `pytest_collection_modifyitems()` - Dynamically patches configured functions

### Function Patching
- Uses environment variable `PYTEST_PATCH_FUNCTIONS` for configuration
- Format: `module.function` (e.g., `test_example.do_something`)  
- Multiple functions: comma-separated list
- Works with functions that already have other decorators
- Automatically avoids double-patching the same function