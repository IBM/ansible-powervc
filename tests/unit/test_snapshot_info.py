import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import snapshot_info


TEST_SNAPSHOT_NAME = "test_snapshot"
TEST_SNAPSHOT_ID = "test_snapshot_id"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_SNAPSHOT_NAME,
        "id": None,
    }

    module.conn = mock.Mock()
    module.conn.auth_token = TEST_AUTH_TOKEN
    module.conn.session = mock.Mock()
    module.conn.session.get_project_id.return_value = TEST_TENANT_ID
    module.conn.block_storage = mock.Mock()

    module.exit_json = mock.Mock()
    module.fail_json = mock.Mock()

    return module


# Replaces snapshot_ops with a mock to prevent real API calls.
@pytest.fixture
def mock_snapshot_ops(monkeypatch):
    mock_ops = mock.Mock()

    monkeypatch.setattr(
        snapshot_info,
        "snapshot_ops",
        mock_ops,
    )

    return mock_ops


# Verifies that snapshot details are fetched successfully using snapshot name.
def test_run_with_snapshot_name(module, mock_snapshot_ops):
    snapshot = mock.Mock()
    snapshot.id = TEST_SNAPSHOT_ID

    module.params["name"] = TEST_SNAPSHOT_NAME
    module.params["id"] = None

    module.conn.block_storage.find_snapshot.return_value = snapshot
    mock_snapshot_ops.return_value = {
        "name": TEST_SNAPSHOT_NAME,
        "id": TEST_SNAPSHOT_ID,
    }

    snapshot_info.SnapshotInfoModule.run(module)

    module.conn.block_storage.find_snapshot.assert_called_once_with(
        TEST_SNAPSHOT_NAME,
        ignore_missing=False,
    )

    mock_snapshot_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_SNAPSHOT_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result={
            "name": TEST_SNAPSHOT_NAME,
            "id": TEST_SNAPSHOT_ID,
        },
    )


# Verifies that snapshot details are fetched successfully using snapshot ID.
def test_run_with_snapshot_id(module, mock_snapshot_ops):
    module.params["name"] = None
    module.params["id"] = TEST_SNAPSHOT_ID

    expected_result = {
        "name": TEST_SNAPSHOT_NAME,
        "id": TEST_SNAPSHOT_ID,
    }

    mock_snapshot_ops.return_value = expected_result

    snapshot_info.SnapshotInfoModule.run(module)

    module.conn.block_storage.find_snapshot.assert_not_called()

    mock_snapshot_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_SNAPSHOT_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=expected_result,
    )


# Verifies that the correct snapshot ID is passed to snapshot_ops.
def test_run_passes_snapshot_id(module, mock_snapshot_ops):
    snapshot = mock.Mock()
    snapshot.id = TEST_SNAPSHOT_ID

    module.params["name"] = TEST_SNAPSHOT_NAME
    module.params["id"] = None

    module.conn.block_storage.find_snapshot.return_value = snapshot
    mock_snapshot_ops.return_value = {"status": "success"}

    snapshot_info.SnapshotInfoModule.run(module)

    mock_snapshot_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_SNAPSHOT_ID,
    )


# Verifies that the operation fails when the snapshot name is not found.
def test_run_snapshot_name_not_found(module, mock_snapshot_ops):
    module.params["name"] = TEST_SNAPSHOT_NAME
    module.params["id"] = None

    module.conn.block_storage.find_snapshot.side_effect = Exception(
        "Snapshot not found"
    )

    with pytest.raises(Exception, match="Snapshot not found"):
        snapshot_info.SnapshotInfoModule.run(module)

    mock_snapshot_ops.assert_not_called()