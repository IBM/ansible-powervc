import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import unmanage_vm


TEST_VM_ID = "test_vm_id"
TEST_VM_NAME = "test_vm_name"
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
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.conn.compute.find_server.return_value.id = TEST_VM_ID

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


# Replaces unmanage_ops with a mock to prevent real API calls.
@pytest.fixture
def mock_unmanage_ops(monkeypatch):
    mock_ops = mock.Mock()

    monkeypatch.setattr(
        unmanage_vm,
        "unmanage_ops",
        mock_ops,
    )

    return mock_ops


# Verifies successful VM unmanage operation using VM name.
def test_run_with_vm_name(module, mock_unmanage_ops):
    mock_unmanage_ops.return_value = TEST_RESULT

    unmanage_vm.UnmanageVMModule.run(module)

    module.conn.compute.find_server.assert_called_once_with(
        TEST_VM_NAME,
        ignore_missing=False,
    )

    mock_unmanage_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies successful VM unmanage operation using VM ID.
def test_run_with_vm_id(module, mock_unmanage_ops):
    module.params["name"] = None
    module.params["id"] = TEST_VM_ID

    mock_unmanage_ops.return_value = TEST_RESULT

    unmanage_vm.UnmanageVMModule.run(module)

    module.conn.compute.find_server.assert_not_called()

    mock_unmanage_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )

    module.fail_json.assert_not_called()


# Verifies successful execution when unmanage_ops returns an empty result.
def test_run_with_empty_result(module, mock_unmanage_ops):
    mock_unmanage_ops.return_value = {}

    unmanage_vm.UnmanageVMModule.run(module)

    module.exit_json.assert_called_once_with(
        changed=True,
        result={},
    )

    module.fail_json.assert_not_called()


# Verifies VM lookup failure using the VM name.
def test_run_vm_name_not_found(module, mock_unmanage_ops):
    module.conn.compute.find_server.side_effect = Exception(
        "VM not found"
    )

    with pytest.raises(Exception, match="VM not found"):
        unmanage_vm.UnmanageVMModule.run(module)

    module.conn.compute.find_server.assert_called_once_with(
        TEST_VM_NAME,
        ignore_missing=False,
    )

    mock_unmanage_ops.assert_not_called()

    module.exit_json.assert_not_called()
    module.fail_json.assert_not_called()
