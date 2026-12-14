
import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import consistency_group


TEST_GROUP_ID = "test_group_id"
TEST_GROUP_NAME = "test_group"
TEST_NEW_GROUP_NAME = "new_test_group"
TEST_DESCRIPTION = "test_description"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_RESULT = {"status": "success"}
TEST_VOLUME_ID = "test_volume_id"
TEST_VOLUME_TYPE = "test_volume_type"


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "state": "present",
        "id": None,
        "name": TEST_GROUP_NAME,
        "description": TEST_DESCRIPTION,
        "group_type": "test_group_type",
        "storage_templates": [TEST_VOLUME_TYPE],
        "volume_names": None,
        "volume_ids": None,
        "delete_volumes": True,
        "update": None,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.check_mode = False

    return module


# Replaces consistency group operations with mocks.
@pytest.fixture
def mock_group_ops(monkeypatch):
    mock_create = mock.Mock()
    mock_update = mock.Mock()
    mock_get = mock.Mock()
    mock_delete = mock.Mock()

    monkeypatch.setattr(consistency_group, "createcg_ops", mock_create)
    monkeypatch.setattr(consistency_group, "updatecg_ops", mock_update)
    monkeypatch.setattr(consistency_group, "getcg_ops", mock_get)
    monkeypatch.setattr(consistency_group, "deletecg_ops", mock_delete)

    return mock.Mock(
        create=mock_create,
        update=mock_update,
        get=mock_get,
        delete=mock_delete,
    )


# Verifies successful consistency group creation.
def test_run_create(module, mock_group_ops):

    mock_group_ops.create.return_value = TEST_RESULT

    consistency_group.ConsistencyGroupModule.run(module)

    mock_group_ops.create.assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        name=TEST_GROUP_NAME,
        group_type="test_group_type",
        volume_types=[TEST_VOLUME_TYPE],
        description=TEST_DESCRIPTION,
        vol_data=None,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


# Verifies fetching all consistency groups.
def test_run_get_all(module, mock_group_ops):

    module.params["name"] = None

    mock_group_ops.get.return_value = TEST_RESULT

    consistency_group.ConsistencyGroupModule.run(module)

    mock_group_ops.get.assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


# Verifies fetching a consistency group using its ID.
def test_run_get_by_id(module, mock_group_ops):

    module.params["id"] = TEST_GROUP_ID
    module.params["name"] = None

    mock_group_ops.get.return_value = TEST_RESULT

    consistency_group.ConsistencyGroupModule.run(module)

    mock_group_ops.get.assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


# Verifies successful consistency group deletion.
def test_run_delete(module, mock_group_ops):

    module.params["state"] = "absent"
    module.params["id"] = TEST_GROUP_ID

    mock_group_ops.delete.return_value = TEST_RESULT

    consistency_group.ConsistencyGroupModule.run(module)

    mock_group_ops.delete.assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
        delete_volumes=True,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


# Verifies successful consistency group update.
def test_run_update(module, mock_group_ops):

    module.params["id"] = TEST_GROUP_ID
    module.params["name"] = TEST_NEW_GROUP_NAME
    module.params["description"] = None

    existing_group = mock.Mock()
    existing_group.name = TEST_GROUP_NAME
    existing_group.description = TEST_DESCRIPTION

    module.conn.block_storage.get_group.return_value = existing_group

    mock_group_ops.update.return_value = TEST_RESULT

    consistency_group.ConsistencyGroupModule.run(module)

    mock_group_ops.update.assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
        update_payload={"name": TEST_NEW_GROUP_NAME},
        vol_data={},
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


# Verifies failure when consistency group ID is missing during deletion.
def test_run_delete_without_id(module, mock_group_ops):

    module.params["state"] = "absent"
    module.params["id"] = None

    consistency_group.ConsistencyGroupModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="id is required when state=absent",
        changed=False,
    )

    mock_group_ops.delete.assert_not_called()


# Verifies failure when group name is missing during creation.
def test_run_create_without_name(module, mock_group_ops):

    module.params["name"] = None
    module.params["id"] = None
    module.params["storage_templates"] = None

    consistency_group.ConsistencyGroupModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="name is required for create operation",
        changed=False,
    )

    mock_group_ops.create.assert_not_called()


# Verifies failure when no volume type is provided during creation.
def test_run_create_without_volume_type(module, mock_group_ops):

    module.params["storage_templates"] = None

    consistency_group.ConsistencyGroupModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="At least one volume type must be provided",
        changed=False,
    )

    mock_group_ops.create.assert_not_called()
