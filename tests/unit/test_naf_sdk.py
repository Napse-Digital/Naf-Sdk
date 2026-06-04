import pytest
from naf_sdk import __version__ as naf_sdk_version
from napse_core import __version__ as napse_core_version

pytestmark = pytest.mark.unit


def test_naf_sdk_version():
    assert naf_sdk_version == "0.0.0"


def test_napse_core_version():
    assert napse_core_version == "0.0.0"
