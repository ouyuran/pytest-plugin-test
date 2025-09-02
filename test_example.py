import pytest


@pytest.fixture(scope="session", autouse=True)
def session_fixture():
    """Session-scoped fixture for testing"""
    print("  [session_fixture setup]")
    yield "session_data"
    print("  [session_fixture teardown]")

@pytest.fixture(autouse=True)
def case_fixture():
    yield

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