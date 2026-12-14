
import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import volume_attach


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
        volume_attach,
        "volume_ops",
        mock_ops,
    )

    return mock_ops


# Verifies successful volume attachment using VM name and volume name.
def test_run_with_vm_name_and_volume_name(module, mock_volume_ops):
    mock_volume_ops.return_value = TEST_RESULT

    volume_attach.VolumeAttachVMModule.run(module)

    module.conn.compute.find_server.assert_called_once_with(
        TEST_VM_NAME,
        ignore_missing=False,
    )

    module.conn.block_storage.find_volume.assert_called_once_with(
        TEST_VOLUME_NAME,
        ignore_missing=False,
    )

    expected_data = {
        "bulkVolumeAttach": {
            "volumeAttachment": [
                {"volumeId": TEST_VOLUME_ID}
            ]
        }
    }

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
        expected_data,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies successful volume attachment using VM ID and volume IDs.
def test_run_with_vm_id_and_volume_id(module, mock_volume_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VM_ID
    module.params["volume_name"] = None
    module.params["volume_id"] = [TEST_VOLUME_ID]

    mock_volume_ops.return_value = TEST_RESULT

    volume_attach.VolumeAttachVMModule.run(module)

    module.conn.compute.find_server.assert_not_called()
    module.conn.block_storage.find_volume.assert_not_called()

    expected_data = {
        "bulkVolumeAttach": {
            "volumeAttachment": [
                {"volumeId": TEST_VOLUME_ID}
            ]
        }
    }

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
        expected_data,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies successful volume attachment using VM name and multiple volume IDs.
def test_run_with_multiple_volume_ids(module, mock_volume_ops):
    module.params["volume_name"] = None
    module.params["volume_id"] = [
        "volume_id_1",
        "volume_id_2",
        "volume_id_3",
    ]

    mock_volume_ops.return_value = TEST_RESULT

    volume_attach.VolumeAttachVMModule.run(module)

    expected_data = {
        "bulkVolumeAttach": {
            "volumeAttachment": [
                {"volumeId": "volume_id_1"},
                {"volumeId": "volume_id_2"},
                {"volumeId": "volume_id_3"},
            ]
        }
    }

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
        expected_data,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies that volume lookup failure is raised when volume name is invalid.
def test_run_volume_name_not_found(module, mock_volume_ops):
    module.conn.block_storage.find_volume.side_effect = Exception(
        "Volume not found"
    )

    with pytest.raises(Exception, match="Volume not found"):
        volume_attach.VolumeAttachVMModule.run(module)

    module.conn.block_storage.find_volume.assert_called_once_with(
        TEST_VOLUME_NAME,
        ignore_missing=False,
    )

    mock_volume_ops.assert_not_called()

    module.exit_json.assert_not_called()
    module.fail_json.assert_not_called()