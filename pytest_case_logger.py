import pytest
import sys
import functools
import importlib
import os


def log_function_call(func):
    """Decorator to log function calls"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        func_name = func.__name__
        print(f"{func_name} start==================")
        result = func(*args, **kwargs)
        print(f"{func_name} end====================")
        return result
    return wrapper


def get_patch_functions():
    """Get list of functions to patch from environment variable"""
    patch_functions_env = os.getenv('PYTEST_PATCH_FUNCTIONS', '')
    if patch_functions_env:
        # Support comma-separated list
        return [func.strip() for func in patch_functions_env.split(',') if func.strip()]
    return []


def pytest_runtest_setup(item):
    """Called before each test case runs"""
    case_name = item.nodeid.split("::")[-1]
    print(f"{case_name} start")


def pytest_runtest_teardown(item, nextitem):
    """Called after each test case completes"""
    case_name = item.nodeid.split("::")[-1]
    print(f"{case_name} end")


@pytest.hookimpl(tryfirst=True)
def pytest_fixture_setup(fixturedef, request):
    """Called before each fixture is set up"""
    fixture_name = fixturedef.argname
    scope = fixturedef.scope
    print(f"{fixture_name} (fixture, scope={scope}) start")


@pytest.hookimpl(trylast=True)
def pytest_fixture_post_finalizer(fixturedef, request):
    """Called after each fixture is torn down"""
    fixture_name = fixturedef.argname
    scope = fixturedef.scope
    print(f"{fixture_name} (fixture, scope={scope}) end")

def pytest_runtest_call(item):
    case_name = item.nodeid.split("::")[-1]
    print(f"{case_name} call")

def pytest_collection_modifyitems(config, items):
    """Called after test collection is completed"""
    # Get list of functions to patch from environment variable
    patch_functions = get_patch_functions()
    
    if not patch_functions:
        # Default behavior: patch do_something if it exists
        patch_functions = ['test_example.do_something']
    
    # Track patched functions to avoid double patching
    patched_functions = set()
    
    for patch_spec in patch_functions:
        try:
            if '.' not in patch_spec:
                print(f"Warning: Invalid patch specification '{patch_spec}'. Expected format: module.function")
                continue
                
            module_name, function_name = patch_spec.rsplit('.', 1)
            
            # Try to find the module in already loaded modules
            target_module = None
            for loaded_module_name, loaded_module in sys.modules.items():
                if loaded_module_name.endswith(module_name) or loaded_module_name == module_name:
                    target_module = loaded_module
                    break
            
            if target_module is None:
                # Try to import the module
                try:
                    target_module = importlib.import_module(module_name)
                except ImportError:
                    print(f"Warning: Could not import module '{module_name}'")
                    continue
            
            if hasattr(target_module, function_name):
                func_key = f"{module_name}.{function_name}"
                if func_key not in patched_functions:
                    original_func = getattr(target_module, function_name)
                    if callable(original_func):
                        # Check if already patched to avoid double patching
                        if not hasattr(original_func, '__wrapped__'):
                            decorated_func = log_function_call(original_func)
                            setattr(target_module, function_name, decorated_func)
                            patched_functions.add(func_key)
                            print(f"Patched function: {patch_spec}")
                        else:
                            print(f"Function {patch_spec} already patched")
                    else:
                        print(f"Warning: {patch_spec} is not callable")
                else:
                    print(f"Function {patch_spec} already processed")
            else:
                print(f"Warning: Function '{function_name}' not found in module '{module_name}'")
                
        except Exception as e:
            print(f"Error patching {patch_spec}: {e}")


# def pytest_runtest_logreport():
#     print("report...")