# Pytest Case Logger Plugin

A simple pytest plugin that prints "{case_name} start" before each test case and "{case_name} end" after each test case.

## Files Created

- `pytest_case_logger.py` - The main plugin implementation
- `pyproject.toml` - UV/modern Python project configuration  
- `test_example.py` - Test file with two test cases to verify the plugin

## Prerequisites

Install [uv](https://docs.astral.sh/uv/) if you haven't already:
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
# or
pip install uv
```

## Usage

Run the tests to see the plugin in action:
```bash
uv run pytest test_example.py -v -s
```

No additional installation needed - uv will automatically manage dependencies!

## Expected Output

When running the tests, you should see output similar to:
```
test_first_case start
.test_first_case end
test_second_case start  
.test_second_case end
```

## Plugin Details

The plugin uses two pytest hooks:
- `pytest_runtest_setup()` - Called before each test, prints "{case_name} start"
- `pytest_runtest_teardown()` - Called after each test, prints "{case_name} end"

The case name is extracted from the test item's node ID using `item.nodeid.split("::")[-1]`.