import pytest
import sys
import functools
import importlib
import os
import types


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


# Global state for monkey patching
_patch_functions = []
_patched_functions = set()
_original_import = None


def monkey_patch_import():
    """Install import hook that patches modules as they're imported"""
    global _original_import
    
    if _original_import is None:
        _original_import = __builtins__['__import__']
        
        def patched_import(name, globals=None, locals=None, fromlist=(), level=0):
            # Call original import first
            module = _original_import(name, globals, locals, fromlist, level)
            
            # Try to patch functions in this module
            try_patch_module(module, name)
            
            # If fromlist is specified, also try to patch those submodules
            if fromlist:
                for item in fromlist:
                    if hasattr(module, item):
                        submodule = getattr(module, item)
                        if isinstance(submodule, types.ModuleType):
                            try_patch_module(submodule, f"{name}.{item}")
            
            return module
        
        __builtins__['__import__'] = patched_import


def try_patch_module(module, module_name):
    """Try to patch functions in a given module"""
    global _patch_functions, _patched_functions
    
    if not _patch_functions or not module:
        return
        
    for patch_spec in _patch_functions:
        try:
            if '.' not in patch_spec:
                continue
                
            spec_module, function_name = patch_spec.rsplit('.', 1)
            
            # Check if this module matches the patch spec
            should_patch = False
            if module_name == spec_module:
                should_patch = True
            elif module_name.endswith('.' + spec_module):
                should_patch = True
            
            if should_patch and hasattr(module, function_name):
                func_key = f"{module_name}.{function_name}"
                if func_key not in _patched_functions:
                    original_func = getattr(module, function_name)
                    if callable(original_func):
                        decorated_func = log_function_call(original_func)
                        setattr(module, function_name, decorated_func)
                        _patched_functions.add(func_key)
                        print(f"Patched function: {patch_spec} -> {func_key}")
                        
        except Exception as e:
            pass  # Silently ignore errors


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

def pytest_configure(config):
    """Called after command line options have been parsed - set up monkey patching"""
    global _patch_functions
    
    # Get list of functions to patch from environment variable
    _patch_functions = get_patch_functions()
    
    if not _patch_functions:
        # Default behavior: patch do_something if it exists
        _patch_functions = ['test_example.do_something']
    
    # Install monkey patch import hook to catch all future imports
    monkey_patch_import()
    
    # Patch any modules that are already loaded (usually few at this stage)
    patch_existing_modules()


def patch_existing_modules():
    """Patch functions in modules that are already loaded"""
    for module_name, module in list(sys.modules.items()):
        if module is not None:
            try_patch_module(module, module_name)


def pytest_collection_modifyitems(config, items):
    """Called after test collection is completed"""
    # IMPORTANT: Test modules are imported during collection, not caught by import hook
    # because test files themselves don't trigger module import - they are executed directly
    # This patches functions defined in test files (like test_example.do_something)
    patch_existing_modules()


# def pytest_runtest_logreport():
#     print("report...")