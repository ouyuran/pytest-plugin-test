import pytest
import functools


def other_decorator(func):
    """Another decorator for testing"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print("  [other_decorator before]")
        result = func(*args, **kwargs)
        print("  [other_decorator after]") 
        return result
    return wrapper


@pytest.fixture(scope="session", autouse=True)
def session_fixture():
    """Session-scoped fixture for testing"""
    print("  [session_fixture setup]")
    yield "session_data"
    print("  [session_fixture teardown]")

@pytest.fixture(autouse=True)
def case_fixture():
    yield

@other_decorator
def do_something():
    pass

def test_first_case(session_fixture):
    """First test case to verify plugin functionality"""
    do_something()
    assert 1 + 1 == 2
    assert session_fixture == "session_data"


def test_second_case():
    do_something()
    """Second test case to verify plugin functionality"""
    
    # Import and call another function for testing
    from another_module import another_function
    another_function()
    
    assert "hello" == "hello"