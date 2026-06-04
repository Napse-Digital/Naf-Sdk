import pytest
from naf_api import __version__ as naf_api_version
from naf_mcp import __version__ as naf_mcp_version
from naf_worker import __version__ as naf_worker_version

pytestmark = pytest.mark.unit


def test_naf_api_version():
    assert naf_api_version == "0.0.0"


def test_naf_mcp_version():
    assert naf_mcp_version == "0.0.0"


def test_naf_worker_version():
    assert naf_worker_version == "0.0.0"
