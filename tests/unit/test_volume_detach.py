import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import volume_detach


TEST_VM_ID = "test_vm_id"
TEST_VM_NAME = "test_vm_name"
TEST_VOLUME_ID = "test_volume_id"
TEST_VOLUME_NAME = "test_volume_name"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_RESULT = {"status": "success"}


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_VM_NAME,
        "id": None,
        "volume_name": [TEST_VOLUME_NAME],
        "volume_id": None,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.conn.compute.find_server.return_value.id = TEST_VM_ID
    module.conn.block_storage.find_volume.return_value.id = TEST_VOLUME_ID

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


# Replaces volume_ops with a mock to prevent real API calls.
@pytest.fixture
def mock_volume_ops(monkeypatch):
    mock_ops = mock.Mock()

    monkeypatch.setattr(
        volume_detach,
        "volume_ops",
        mock_ops,
    )

    return mock_ops


# Verifies successful volume detachment using VM name and multiple volume names.
def test_run_with_vm_name_and_multiple_volume_names(module, mock_volume_ops):
    volume_names = ["volume_name_1", "volume_name_2", "volume_name_3"]

    volume_ids = ["volume_id_1", "volume_id_2", "volume_id_3"]

    module.params["volume_name"] = volume_names

    module.conn.block_storage.find_volume.side_effect = [
        mock.Mock(id=volume_id)
        for volume_id in volume_ids
    ]

    mock_volume_ops.return_value = TEST_RESULT

    volume_detach.VolumeDetachVMModule.run(module)

    module.conn.compute.find_server.assert_called_once_with(
        TEST_VM_NAME,
        ignore_missing=False,
    )

    expected_volume_ids = []

    for name in volume_names:
        module.conn.block_storage.find_volume.assert_any_call(
            name,
            ignore_missing=False,
        )

    expected_volume_ids = volume_ids

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
        expected_volume_ids,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies successful volume detachment using VM ID and multiple volume IDs.
def test_run_with_vm_id_and_multiple_volume_ids(module, mock_volume_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VM_ID
    module.params["volume_name"] = None

    volume_ids = [
        "volume_id_1",
        "volume_id_2",
        "volume_id_3",
    ]

    module.params["volume_id"] = volume_ids

    mock_volume_ops.return_value = TEST_RESULT

    volume_detach.VolumeDetachVMModule.run(module)

    module.conn.compute.find_server.assert_not_called()
    module.conn.block_storage.find_volume.assert_not_called()

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
        volume_ids,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies successful volume detachment using VM ID and a single volume ID.
def test_run_with_single_volume_id(module, mock_volume_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VM_ID
    module.params["volume_name"] = None
    module.params["volume_id"] = [TEST_VOLUME_ID]

    mock_volume_ops.return_value = TEST_RESULT

    volume_detach.VolumeDetachVMModule.run(module)

    module.conn.compute.find_server.assert_not_called()
    module.conn.block_storage.find_volume.assert_not_called()

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
        [TEST_VOLUME_ID],
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()

