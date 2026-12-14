import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import consistency_group


TEST_GROUP_ID = "test_group_id"
TEST_GROUP_NAME = "test_group"
TEST_NEW_GROUP_NAME = "new_test_group"
TEST_RESULT = {"id": TEST_GROUP_ID}
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "tenant_id"


# Create a ConsistencyGroupModule object without running its constructor.
def create_module():
    module = consistency_group.ConsistencyGroupModule.__new__(
        consistency_group.ConsistencyGroupModule
    )

    module.params = {}
    module.check_mode = False
    module.conn = mock.Mock()

    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


# Test 1: Verify successful creation of a consistency group.
def test_create_consistency_group(monkeypatch):
    module = create_module()

    module.params = {
        "state": "present",
        "id": None,
        "name": TEST_GROUP_NAME,
        "group_type": "generic",
        "description": "Test consistency group",
        "storage_templates": ["template1"],
        "volume_names": None,
        "volume_ids": None,
        "delete_volumes": True,
        "update": None,
    }

    create_mock = mock.Mock(return_value=TEST_RESULT)
    monkeypatch.setattr(
        consistency_group, "createcg_ops", create_mock
    )

    module.run()

    assert create_mock.called
    assert module.exit_json.called


# Test 2: Verify successful retrieval of all consistency groups.
def test_get_all_consistency_groups(monkeypatch):
    module = create_module()

    module.params = {
        "state": "present",
        "id": None,
        "name": None,
    }

    get_mock = mock.Mock(return_value=TEST_RESULT)
    monkeypatch.setattr(
        consistency_group, "getcg_ops", get_mock
    )

    # Simulate Ansible exit_json behavior.
    def stop_module(**kwargs):
        raise SystemExit

    module.exit_json = stop_module

    with pytest.raises(SystemExit):
        module.run()

    assert get_mock.called


# Test 3: Verify successful retrieval of a consistency group by ID.
def test_get_consistency_group_by_id(monkeypatch):
    module = create_module()

    module.params = {
        "state": "present",
        "id": TEST_GROUP_ID,
        "name": None,
        "description": None,
        "update": None,
        "volume_names": None,
        "volume_ids": None,
    }

    get_mock = mock.Mock(return_value=TEST_RESULT)
    monkeypatch.setattr(
        consistency_group, "getcg_ops", get_mock
    )

    def stop_module(**kwargs):
        raise SystemExit

    module.exit_json = stop_module

    with pytest.raises(SystemExit):
        module.run()

    assert get_mock.called


# Test 4: Verify successful update of a consistency group name.
def test_update_consistency_group(monkeypatch):
    module = create_module()

    module.params = {
        "state": "present",
        "id": TEST_GROUP_ID,
        "name": TEST_NEW_GROUP_NAME,
        "description": None,
        "update": None,
        "volume_names": None,
        "volume_ids": None,
    }

    existing_group = mock.Mock()
    existing_group.name = TEST_GROUP_NAME
    existing_group.description = "Old description"

    module.conn.block_storage.get_group.return_value = existing_group

    update_mock = mock.Mock(return_value=TEST_RESULT)
    monkeypatch.setattr(
        consistency_group, "updatecg_ops", update_mock
    )

    module.run()

    assert module.conn.block_storage.get_group.called
    assert update_mock.called
    assert module.exit_json.called


# Test 5: Verify successful deletion of a consistency group.
def test_delete_consistency_group(monkeypatch):
    module = create_module()

    module.params = {
        "state": "absent",
        "id": TEST_GROUP_ID,
        "delete_volumes": True,
    }

    delete_mock = mock.Mock(return_value=TEST_RESULT)
    monkeypatch.setattr(
        consistency_group, "deletecg_ops", delete_mock
    )

    module.run()

    assert delete_mock.called
    assert module.exit_json.called
