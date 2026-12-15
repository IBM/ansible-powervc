import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import volume_type_info


TEST_VOL_TYPE_NAME = "test_volume_type"
TEST_VOL_TYPE_ID = "test_volume_type_id"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"
TEST_RESULT = {"status": "success"}


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_VOL_TYPE_NAME,
        "id": None,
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
        volume_type_info,
        "volume_ops",
        mock_ops,
    )

    return mock_ops


# Verifies successful volume type details fetch using volume type name.
def test_run_with_name(module, mock_volume_ops):

    volume_type = mock.Mock()
    volume_type.id = TEST_VOL_TYPE_ID

    module.params["name"] = TEST_VOL_TYPE_NAME
    module.params["id"] = None

    module.conn.block_storage.find_type.return_value = volume_type
    mock_volume_ops.return_value = TEST_RESULT

    volume_type_info.VolumeTypeInfoModule.run(module)

    module.conn.block_storage.find_type.assert_called_once_with(
        TEST_VOL_TYPE_NAME,
        ignore_missing=False,
    )

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOL_TYPE_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=False,
        result=TEST_RESULT,
    )


# Verifies successful volume type details fetch using volume type ID.
def test_run_with_id(module, mock_volume_ops):

    module.params["name"] = None
    module.params["id"] = TEST_VOL_TYPE_ID

    mock_volume_ops.return_value = TEST_RESULT

    volume_type_info.VolumeTypeInfoModule.run(module)

    module.conn.block_storage.find_type.assert_not_called()

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOL_TYPE_ID,
    )

    module.exit_json.assert_called_once_with(
        changed=False,
        result=TEST_RESULT,
    )


# Verifies that the name parameter is used for volume type lookup.
def test_run_name_parameter(module, mock_volume_ops):

    volume_type = mock.Mock()
    volume_type.id = TEST_VOL_TYPE_ID

    module.params["name"] = TEST_VOL_TYPE_NAME
    module.params["id"] = None

    module.conn.block_storage.find_type.return_value = volume_type
    mock_volume_ops.return_value = TEST_RESULT

    volume_type_info.VolumeTypeInfoModule.run(module)

    module.conn.block_storage.find_type.assert_called_once()

    args, kwargs = module.conn.block_storage.find_type.call_args

    assert args[0] == TEST_VOL_TYPE_NAME
    assert kwargs["ignore_missing"] is False

