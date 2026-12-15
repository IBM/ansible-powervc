
import pytest
from unittest import mock
import base64

from ansible_collections.ibm.powervc.plugins.modules import server


TEST_VM_NAME = "test_vm"
TEST_VM_ID = "test_vm_id"
TEST_FLAVOR = "test_flavor"
TEST_FLAVOR_ID = "test_flavor_id"
TEST_IMAGE = "test_image"
TEST_IMAGE_ID = "test_image_id"
TEST_HOST = "test_host"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_NETWORK_ID = "test_network_id"
TEST_VOLUME_ID = "test_volume_id"
TEST_TEMPLATE_ID = "test_template_id"


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_VM_NAME,
        "id": None,
        "state": "present",
        "image": TEST_IMAGE,
        "flavor": TEST_FLAVOR,
        "host": TEST_HOST,
        "max_count": 1,
        "collocation_rule_name": None,
        "nics": [{"network_id": TEST_NETWORK_ID}],
        "image_volume_override": [],
        "key_name": None,
        "user_data": None,
        "volume_name": [],
        "volume_id": [],
        "scg_id": None,
        "virtual_serial_number": None,
        "pmem_volume": [],
        "affinity": {},
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session = mock.Mock()
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.conn.compute.find_flavor.return_value = mock.Mock(
        id=TEST_FLAVOR_ID
    )

    module.conn.compute.find_image.return_value = mock.Mock(
        id=TEST_IMAGE_ID
    )

    module.conn.block_storage = mock.Mock()

    module._parse_nics = mock.Mock(
        return_value=[{"uuid": TEST_NETWORK_ID}]
    )

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


# Replaces server operations and helper functions with mocks.
@pytest.fixture
def mock_server_ops(monkeypatch):
    mock_ops = mock.Mock()
    mock_flavor = mock.Mock(return_value="prepared_flavor")
    mock_collocation = mock.Mock(return_value=None)

    monkeypatch.setattr(
        server,
        "server_ops",
        mock_ops,
    )

    monkeypatch.setattr(
        server,
        "server_flavor",
        mock_flavor,
    )

    monkeypatch.setattr(
        server,
        "get_collocation_rules_id",
        mock_collocation,
    )

    return mock_ops, mock_flavor, mock_collocation


# Verifies that a VM is created successfully.
def test_run_create_vm(module, mock_server_ops):
    mock_ops, mock_flavor, mock_collocation = mock_server_ops

    expected_result = {
        "status": "success",
        "message": "VM created successfully",
    }

    mock_ops.return_value = expected_result

    server.ServerOpsModule.run(module)

    expected_vm_data = {
        "server": {
            "name": TEST_VM_NAME,
            "imageRef": TEST_IMAGE_ID,
            "key_name": None,
            "availability_zone": ":" + TEST_HOST,
            "block_device_mapping_v2": [],
            "max_count": 1,
            "config_drive": True,
            "user_data": None,
            "networks": [{"uuid": TEST_NETWORK_ID}],
            "metadata": {
                "primary_network": TEST_NETWORK_ID
            },
            "flavor": "prepared_flavor",
        },
        "os:scheduler_hints": None,
    }

    mock_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_NAME,
        "present",
        expected_vm_data,
        vm_id=None,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=expected_result,
    )


# Verifies that a VM is deleted successfully using its ID.
def test_run_delete_vm(module, mock_server_ops):
    mock_ops, mock_flavor, mock_collocation = mock_server_ops

    module.params["state"] = "absent"
    module.params["id"] = TEST_VM_ID

    expected_result = {
        "status": "success",
        "message": "VM deleted successfully",
    }

    mock_ops.return_value = expected_result

    server.ServerOpsModule.run(module)

    mock_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VM_NAME,
        "absent",
        None,
        vm_id=TEST_VM_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=expected_result,
    )

    mock_flavor.assert_not_called()
    mock_collocation.assert_not_called()


# Verifies that the module handles exceptions from server_ops.
def test_run_server_ops_exception(module, mock_server_ops):
    mock_ops, mock_flavor, mock_collocation = mock_server_ops

    module.params["state"] = "absent"

    mock_ops.side_effect = Exception(
        "Unable to perform server operation"
    )

    server.ServerOpsModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="An unexpected error occurred: Unable to perform server operation",
        changed=False,
    )

    module.exit_json.assert_not_called()
