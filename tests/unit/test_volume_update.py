import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import volume_update


TEST_VOLUME_NAME = "test_volume"
TEST_VOLUME_ID = "test_volume_id"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_SIZE = 100
TEST_ENABLE_SHARING_VM = True
TEST_RESULT = {"status": "success"}


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_VOLUME_NAME,
        "id": None,
        "size": None,
        "enable_sharing_vm": None,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN

    module.conn.session = mock.Mock()
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID
    module.conn.block_storage = mock.Mock()

    return module


# Replaces volume_ops with a mock to prevent real API calls.
@pytest.fixture
def mock_volume_ops(monkeypatch):
    mock_ops = mock.Mock()

    monkeypatch.setattr(
        volume_update,
        "volume_ops",
        mock_ops,
    )

    return mock_ops


# Verifies successful volume update using volume name.
def test_run_with_name(module, mock_volume_ops):
    volume = mock.Mock()
    volume.id = TEST_VOLUME_ID

    module.params["name"] = TEST_VOLUME_NAME
    module.params["id"] = None
    module.params["size"] = None
    module.params["enable_sharing_vm"] = None

    module.conn.block_storage.find_volume.return_value = volume
    mock_volume_ops.return_value = TEST_RESULT

    volume_update.VolumeUpdateModule.run(module)

    module.conn.block_storage.find_volume.assert_called_once_with(
        TEST_VOLUME_NAME,
        ignore_missing=False,
    )

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOLUME_ID,
        None,
        None,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies successful volume update using volume ID.
def test_run_with_id(module, mock_volume_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VOLUME_ID
    module.params["size"] = None
    module.params["enable_sharing_vm"] = None

    mock_volume_ops.return_value = TEST_RESULT

    volume_update.VolumeUpdateModule.run(module)

    module.conn.block_storage.find_volume.assert_not_called()

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOLUME_ID,
        None,
        None,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies successful volume size update using volume ID.
def test_run_with_size(module, mock_volume_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VOLUME_ID
    module.params["size"] = TEST_SIZE
    module.params["enable_sharing_vm"] = None

    mock_volume_ops.return_value = TEST_RESULT

    volume_update.VolumeUpdateModule.run(module)

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOLUME_ID,
        TEST_SIZE,
        None,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies successful volume sharing update using volume ID.
def test_run_with_enable_sharing_vm(module, mock_volume_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VOLUME_ID
    module.params["size"] = None
    module.params["enable_sharing_vm"] = TEST_ENABLE_SHARING_VM

    mock_volume_ops.return_value = TEST_RESULT

    volume_update.VolumeUpdateModule.run(module)

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOLUME_ID,
        None,
        TEST_ENABLE_SHARING_VM,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies fail_json is called when volume_ops raises an exception.
def test_run_volume_operation_failure(module, monkeypatch):
    module.params["name"] = None
    module.params["id"] = TEST_VOLUME_ID
    module.params["size"] = TEST_SIZE
    module.params["enable_sharing_vm"] = TEST_ENABLE_SHARING_VM

    def raise_volume_error(*args):
        raise Exception("Volume update failed")

    monkeypatch.setattr(
        volume_update,
        "volume_ops",
        raise_volume_error,
    )

    volume_update.VolumeUpdateModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="An unexpected error occurred: Volume update failed",
        changed=True,
    )

    module.exit_json.assert_not_called()
