import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import manage_volume


TEST_VOL_ID = "test_volume_id"
TEST_HOST = "test_host"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_RESULT = {"status": "success"}


@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "id": TEST_VOL_ID,
        "host_metadata_name": TEST_HOST,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session = mock.Mock()
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


@pytest.fixture
def mock_manage_ops(monkeypatch):
    mock_ops = mock.Mock()

    monkeypatch.setattr(
        manage_volume,
        "manage_ops",
        mock_ops,
    )

    return mock_ops


# Verifies that a volume is managed successfully.
def test_run_success(module, mock_manage_ops):
    mock_manage_ops.return_value = TEST_RESULT

    manage_volume.ManageVolModule.run(module)

    mock_manage_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOL_ID,
        TEST_HOST,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# host_metadata_name is missing.
def test_run_with_missing_host(module, mock_manage_ops):
    module.params["host_metadata_name"] = None

    mock_manage_ops.side_effect = Exception(
        "host_metadata_name is required"
    )

    manage_volume.ManageVolModule.run(module)

    module.fail_json.assert_called_once()


# Verifies that fail_json is called when manage_ops raises an exception.
def test_run_manage_operation_failure(module, mock_manage_ops):
    mock_manage_ops.side_effect = Exception(
        "Manage operation failed"
    )

    manage_volume.ManageVolModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="An unexpected error occurred: Manage operation failed",
        changed=True,
    )

    module.exit_json.assert_not_called()
