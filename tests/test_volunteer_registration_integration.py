import ast
from pathlib import Path


def get_app_source():
    return Path("app.py").read_text()


def test_registration_check_runs_after_faq_availability_guard():
    source = get_app_source()

    guard_position = source.index(
        "elif not records:"
    )
    registration_position = source.index(
        "registration_result = check_registration_status()"
    )

    assert guard_position < registration_position


def test_registration_check_is_restricted_to_volunteer_mode():
    tree = ast.parse(get_app_source())

    registration_calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "check_registration_status"
    ]

    assert len(registration_calls) == 1

    source = get_app_source()
    assert (
        'st.session_state.user_role == "volunteer"'
        in source
    )


def test_registration_handler_imports_required_functions():
    source = get_app_source()

    assert "is_volunteer_registration_question" in source
    assert "check_registration_status" in source
    assert "registration_status_reply" in source
