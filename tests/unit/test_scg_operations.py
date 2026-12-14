
import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import scg_operations


TEST_SCG_NAME = "test_scg"
TEST_SCG_ID = "test_scg_id"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_SCG_NAME,
        "id": TEST_SCG_ID,
        "state": "present",
        "action": "create",
        "auto_add_vios": True,
        "include_untagged": False,
        "fc_storage_access": True,
        "boot_connectivity": ["fabric_a"],
        "data_connectivity": ["fabric_b"],
        "vios_redundancy": True,
        "exact_redundancy": False,
        "vios_ids": ["vios_1", "vios_2"],
        "enabled": True,
        "display_name": "Test SCG",
        "cluster_provider_name": "test_cluster",
        "fabric_set_req": "fabric_set",
        "fabric_set_npiv": True,
        "port_tag": "test_tag",
        "ports_per_fabric_npiv": True,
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
        scg_operations,
        "scg_ops",
        mock_ops,
    )

    return mock_ops


# Creates the expected SCG request payload.
def get_expected_data():
    return {
        "storage_connectivity_group": {
            "auto_add_vios": True,
            "include_untagged": False,
            "fc_storage_access": True,
            "boot_connectivity": ["fabric_a"],
            "data_connectivity": ["fabric_b"],
            "vios_ids": ["vios_1", "vios_2"],
            "enabled": True,
            "display_name": "Test SCG",
            "cluster_provider_name": "test_cluster",
            "vios_redundancy": True,
            "exact_redundancy": False,
            "ports_per_fabric_npiv": True,
            "fabric_set_req": "fabric_set",
            "fabric_set_npiv": True,
            "port_tag": "test_tag",
        }
    }


# Verifies that an SCG is created successfully using state present.
def test_run_create_scg(module, mock_scg_ops):
    expected_result = {
        "status": "success",
        "message": "SCG created successfully",
    }

    module.params["state"] = "present"
    module.params["action"] = "create"

    mock_scg_ops.return_value = expected_result

    scg_operations.SCGOpsModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        "present",
        "create",
        TEST_TENANT_ID,
        TEST_SCG_NAME,
        TEST_SCG_ID,
        get_expected_data(),
    )

    module.exit_json.assert_called_once_with(
        changed=False,
        result=expected_result,
    )


# Verifies that an SCG is deleted successfully using state absent.
def test_run_delete_scg(module, mock_scg_ops):
    expected_result = {
        "status": "success",
        "message": "SCG deleted successfully",
    }

    module.params["state"] = "absent"
    module.params["action"] = "delete"

    mock_scg_ops.return_value = expected_result

    scg_operations.SCGOpsModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        "absent",
        "delete",
        TEST_TENANT_ID,
        TEST_SCG_NAME,
        TEST_SCG_ID,
        get_expected_data(),
    )

    module.exit_json.assert_called_once_with(
        changed=False,
        result=expected_result,
    )


# Verifies that the SCG ID is passed correctly to scg_ops.
def test_run_with_scg_id(module, mock_scg_ops):
    module.params["name"] = None
    module.params["id"] = TEST_SCG_ID

    mock_scg_ops.return_value = {"status": "success"}

    scg_operations.SCGOpsModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        "present",
        "create",
        TEST_TENANT_ID,
        None,
        TEST_SCG_ID,
        get_expected_data(),
    )


# Verifies that all SCG configuration parameters are passed correctly.
def test_run_passes_scg_parameters(module, mock_scg_ops):
    module.params["auto_add_vios"] = False
    module.params["include_untagged"] = True
    module.params["enabled"] = False
    module.params["display_name"] = "Updated SCG"

    expected_data = get_expected_data()

    expected_data["storage_connectivity_group"]["auto_add_vios"] = False
    expected_data["storage_connectivity_group"]["include_untagged"] = True
    expected_data["storage_connectivity_group"]["enabled"] = False
    expected_data["storage_connectivity_group"]["display_name"] = "Updated SCG"

    mock_scg_ops.return_value = {"status": "success"}

    scg_operations.SCGOpsModule.run(module)

    mock_scg_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        "present",
        "create",
        TEST_TENANT_ID,
        TEST_SCG_NAME,
        TEST_SCG_ID,
        expected_data,
    )