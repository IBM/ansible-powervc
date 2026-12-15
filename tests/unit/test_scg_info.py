import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import scg_info


TEST_SCG_NAME = "test_scg"
TEST_SCG_ID = "test_scg_id"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "scg_name": TEST_SCG_NAME,
        "scg_id": TEST_SCG_ID,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session = mock.Mock()
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


# Replaces scg_ops with a mock to prevent real API calls.
@pytest.fixture
def mock_scg_ops(monkeypatch):
    mock_ops = mock.Mock()

    monkeypatch.setattr(
        scg_info,
        "scg_ops",
        mock_ops,
    )

    return mock_ops


# Verifies that SCG details are fetched successfully using SCG name.
def test_run_with_scg_name(module, mock_scg_ops):
    expected_result = {
        "name": TEST_SCG_NAME,
        "id": TEST_SCG_ID,
    }

    module.params["scg_name"] = TEST_SCG_NAME
    mock_scg_ops.return_value = expected_result

    scg_info.SCGInfoModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_SCG_NAME,
    )

    module.exit_json.assert_called_once_with(
        changed=False,
        result=expected_result,
    )


# Verifies that all SCG details can be fetched without providing SCG name.
def test_run_without_scg_name(module, mock_scg_ops):
    module.params["scg_name"] = None

    expected_result = [
        {"name": "scg_one", "id": "scg_id_one"},
        {"name": "scg_two", "id": "scg_id_two"},
    ]

    mock_scg_ops.return_value = expected_result

    scg_info.SCGInfoModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        None,
    )


# Verifies that authentication token and tenant ID are passed correctly.
def test_run_passes_connection_details(module, mock_scg_ops):
    module.params["scg_name"] = TEST_SCG_NAME

    mock_scg_ops.return_value = {"status": "success"}

    scg_info.SCGInfoModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_SCG_NAME,
    )


# Verifies that the module handles exceptions raised by scg_ops.
def test_run_scg_ops_exception(module, mock_scg_ops):
    mock_scg_ops.side_effect = Exception(
        "Unable to fetch SCG details"
    )

    scg_info.SCGInfoModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="An unexpected error occurred: Unable to fetch SCG details",
        changed=False,
    )


# Verifies that the module returns SCG details with changed=False.
def test_run_returns_scg_details(module, mock_scg_ops):
    expected_result = {
        "name": TEST_SCG_NAME,
        "id": TEST_SCG_ID,
        "status": "available",
    }

    mock_scg_ops.return_value = expected_result

    scg_info.SCGInfoModule.run(module)

    module.exit_json.assert_called_once_with(
        changed=False,
        result=expected_result,
    )

    module.fail_json.assert_not_called()
