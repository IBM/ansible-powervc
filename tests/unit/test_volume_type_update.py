import pytest
from unittest import mock

from ansible_collections.ibm.powervc.plugins.modules import volume_type_update


TEST_VOL_TYPE_NAME = "test_volume_type"
TEST_VOL_TYPE_ID = "test_volume_type_id"
TEST_AUTH_TOKEN = "test_auth_token"
TEST_TENANT_ID = "test_tenant_id"

TEST_EXTRA_SPECS = {
    "drivers:flashcopy_rate": "50",
    "drivers:grainsize": "256",
}

TEST_RESULT = {"status": "success"}


# Creates a mocked module with test parameters and connection details.
@pytest.fixture
def module():
    module = mock.Mock()

    module.params = {
        "name": TEST_VOL_TYPE_NAME,
        "id": None,
        "extra_specs": TEST_EXTRA_SPECS,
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
        volume_type_update,
        "volume_ops",
        mock_ops,
    )

    return mock_ops


# Verifies successful volume type update using volume type name.
def test_run_with_name(module, mock_volume_ops):

    volume_type = mock.Mock()
    volume_type.id = TEST_VOL_TYPE_ID

    module.params["name"] = TEST_VOL_TYPE_NAME
    module.params["id"] = None
    module.params["extra_specs"] = TEST_EXTRA_SPECS

    module.conn.block_storage.find_type.return_value = volume_type
    mock_volume_ops.return_value = TEST_RESULT

    volume_type_update.VolumeTypeUpdateModule.run(module)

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
        TEST_EXTRA_SPECS,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies successful volume type update using volume type ID.
def test_run_with_id(module, mock_volume_ops):

    module.params["name"] = None
    module.params["id"] = TEST_VOL_TYPE_ID
    module.params["extra_specs"] = TEST_EXTRA_SPECS

    mock_volume_ops.return_value = TEST_RESULT

    volume_type_update.VolumeTypeUpdateModule.run(module)

    module.conn.block_storage.find_type.assert_not_called()

    mock_volume_ops.assert_called_once_with(
        module,
        module.conn,
        TEST_AUTH_TOKEN,
        TEST_TENANT_ID,
        TEST_VOL_TYPE_ID,
        TEST_EXTRA_SPECS,
    )

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies that extra_specs are passed correctly to volume_ops.
def test_run_extra_specs_parameter(module, mock_volume_ops):

    module.params["name"] = None
    module.params["id"] = TEST_VOL_TYPE_ID

    module.params["extra_specs"] = {
        "drivers:flashcopy_rate": "50",
        "drivers:grainsize": "256",
        "drivers:provision_type": "thin",
    }

    mock_volume_ops.return_value = TEST_RESULT

    volume_type_update.VolumeTypeUpdateModule.run(module)

    args, kwargs = mock_volume_ops.call_args

    assert args[4] == TEST_VOL_TYPE_ID
    assert args[5] == module.params["extra_specs"]

    module.exit_json.assert_called_once_with(
        changed=True,
        result=TEST_RESULT,
    )


# Verifies that fail_json is called when volume_ops raises an exception.
def test_run_volume_ops_failure(module, monkeypatch):

    module.params["name"] = None
    module.params["id"] = TEST_VOL_TYPE_ID
    module.params["extra_specs"] = TEST_EXTRA_SPECS

    def raise_error(*args, **kwargs):
        raise Exception("Volume type update failed")

    monkeypatch.setattr(
        volume_type_update,
        "volume_ops",
        raise_error,
    )

    volume_type_update.VolumeTypeUpdateModule.run(module)

    module.fail_json.assert_called_once_with(
        msg="An unexpected error occurred: Volume type update failed",
        changed=True,
    )

    module.exit_json.assert_not_called()


# Verifies that the exception is raised when volume type name is not found.
def test_run_name_not_found(module, mock_volume_ops):

    module.params["name"] = TEST_VOL_TYPE_NAME
    module.params["id"] = None

    def raise_error(*args, **kwargs):
        raise Exception("Volume type not found")

    module.conn.block_storage.find_type = raise_error

    with pytest.raises(Exception, match="Volume type not found"):
        volume_type_update.VolumeTypeUpdateModule.run(module)

    mock_volume_ops.assert_not_called()


# Verifies the module parameter definitions and mutual exclusion.
def test_module_parameters():

    argument_spec = volume_type_update.VolumeTypeUpdateModule.argument_spec
    module_kwargs = volume_type_update.VolumeTypeUpdateModule.module_kwargs

    assert "name" in argument_spec
    assert "id" in argument_spec
    assert "extra_specs" in argument_spec

    assert argument_spec["extra_specs"]["type"] == "dict"

    assert module_kwargs["supports_check_mode"] is True

    assert ["name", "id"] in module_kwargs["mutually_exclusive"]
