import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import consistency_group


TEST_GROUP_ID = "test_group_id"
TEST_GROUP_NAME = "test_group"
TEST_NEW_GROUP_NAME = "new_test_group"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_VOLUME_ID = "test_volume_id"
TEST_VOLUME_TYPE = "test_volume_type"
TEST_DESCRIPTION = "test_description"
TEST_RESULT = {"status": "success"}


@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "state": "present",
        "id": None,
        "name": None,
        "description": None,
        "group_type": None,
        "storage_templates": None,
        "volume_names": None,
        "volume_ids": None,
        "delete_volumes": True,
        "update": None,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.check_mode = False

    module.exit_json = mock.Mock(side_effect=SystemExit)
    module.fail_json = mock.Mock(side_effect=SystemExit)

    return module


@pytest.fixture
def mock_ops(monkeypatch):
    create_mock = mock.Mock()
    update_mock = mock.Mock()
    get_mock = mock.Mock()
    delete_mock = mock.Mock()

    monkeypatch.setattr(consistency_group, "createcg_ops", create_mock)
    monkeypatch.setattr(consistency_group, "updatecg_ops", update_mock)
    monkeypatch.setattr(consistency_group, "getcg_ops", get_mock)
    monkeypatch.setattr(consistency_group, "deletecg_ops", delete_mock)

    return {
        "create": create_mock,
        "update": update_mock,
        "get": get_mock,
        "delete": delete_mock,
    }


def test_get_all_groups(module, mock_ops):
    mock_ops["get"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    mock_ops["get"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


def test_get_group_by_id(module, mock_ops):
    module.params["id"] = TEST_GROUP_ID
    mock_ops["get"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    mock_ops["get"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


def test_create_group(module, mock_ops):
    module.params["name"] = TEST_GROUP_NAME
    module.params["group_type"] = "test_group_type"
    module.params["description"] = TEST_DESCRIPTION
    module.params["storage_templates"] = [TEST_VOLUME_TYPE]

    mock_ops["create"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    mock_ops["create"].assert_called_once_with(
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


def test_create_group_with_volume_ids(module, mock_ops):
    module.params["name"] = TEST_GROUP_NAME
    module.params["volume_ids"] = [TEST_VOLUME_ID]

    module.conn.block_storage.get_volume.return_value.volume_type = (
        TEST_VOLUME_TYPE
    )

    mock_ops["create"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    module.conn.block_storage.get_volume.assert_called_once_with(
        TEST_VOLUME_ID
    )

    mock_ops["create"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        name=TEST_GROUP_NAME,
        group_type=None,
        volume_types=[TEST_VOLUME_TYPE],
        description=None,
        vol_data={"add_volumes": TEST_VOLUME_ID},
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


def test_update_group_name(module, mock_ops):
    module.params["id"] = TEST_GROUP_ID
    module.params["name"] = TEST_NEW_GROUP_NAME

    existing_group = mock.Mock()
    existing_group.name = TEST_GROUP_NAME
    existing_group.description = TEST_DESCRIPTION

    module.conn.block_storage.get_group.return_value = existing_group
    mock_ops["update"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    module.conn.block_storage.get_group.assert_called_once_with(
        TEST_GROUP_ID
    )

    mock_ops["update"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
        update_payload={"name": TEST_NEW_GROUP_NAME},
        vol_data={},
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


def test_update_group_volumes(module, mock_ops):
    module.params["id"] = TEST_GROUP_ID
    module.params["update"] = {
        "add": {
            "volume_ids": [TEST_VOLUME_ID],
        },
        "remove": {
            "volume_ids": ["remove_volume_id"],
        },
    }

    existing_group = mock.Mock()
    existing_group.name = TEST_GROUP_NAME
    existing_group.description = TEST_DESCRIPTION

    module.conn.block_storage.get_group.return_value = existing_group
    mock_ops["update"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    mock_ops["update"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
        update_payload={},
        vol_data={
            "add_volumes": TEST_VOLUME_ID,
            "remove_volumes": "remove_volume_id",
        },
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


def test_delete_group(module, mock_ops):
    module.params["state"] = "absent"
    module.params["id"] = TEST_GROUP_ID

    mock_ops["delete"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    mock_ops["delete"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
        delete_volumes=True,
    )

    module.exit_json.assert_called_once_with(**TEST_RESULT)


def test_delete_group_without_id(module, mock_ops):
    module.params["state"] = "absent"

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="id is required when state=absent",
        changed=False,
    )

    mock_ops["delete"].assert_not_called()


def test_group_not_found(module, mock_ops):
    module.params["id"] = TEST_GROUP_ID
    module.params["name"] = TEST_NEW_GROUP_NAME

    module.conn.block_storage.get_group.return_value = None

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    module.fail_json.assert_called_once_with(
        msg=f"Consistency group with id '{TEST_GROUP_ID}' not found",
        changed=False,
    )

    mock_ops["update"].assert_not_called()


def test_create_group_without_volume_type(module, mock_ops):
    module.params["name"] = TEST_GROUP_NAME

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="At least one volume type must be provided",
        changed=False,
    )

    mock_ops["create"].assert_not_called()


def test_update_group_no_changes(module, mock_ops):
    module.params["id"] = TEST_GROUP_ID
    module.params["name"] = TEST_GROUP_NAME
    module.params["description"] = TEST_DESCRIPTION

    existing_group = mock.Mock()
    existing_group.name = TEST_GROUP_NAME
    existing_group.description = TEST_DESCRIPTION

    module.conn.block_storage.get_group.return_value = existing_group

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    module.exit_json.assert_called_once_with(
        changed=False,
        msg="No updates required",
    )

    mock_ops["update"].assert_not_called()


@pytest.mark.parametrize(
    "delete_volumes",
    [True, False],
)
def test_delete_group_with_delete_volumes(
    module, mock_ops, delete_volumes
):
    module.params["state"] = "absent"
    module.params["id"] = TEST_GROUP_ID
    module.params["delete_volumes"] = delete_volumes

    mock_ops["delete"].return_value = TEST_RESULT

    with pytest.raises(SystemExit):
        consistency_group.ConsistencyGroupModule.run(module)

    mock_ops["delete"].assert_called_once_with(
        mod=module,
        connectn=module.conn,
        authtoken=TEST_AUTH_TOKEN,
        tenant_id=TEST_TENANT_ID,
        group_id=TEST_GROUP_ID,
        delete_volumes=delete_volumes,
    )
