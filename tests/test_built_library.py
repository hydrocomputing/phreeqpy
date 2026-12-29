"""Test of a library made by `scripts/build_library.py`, which starts it."""

import ctypes
import os
from pathlib import Path

import pytest

from phreeqpy.iphreeqc.library import find_library

LIBRARY = os.environ.get("PHREEQPY_TEST_LIBRARY")


@pytest.mark.skipif(not LIBRARY, reason="no library was built")
def test_built_library_is_used():
    assert find_library()[0] == Path(LIBRARY)
    get_version = ctypes.CDLL(LIBRARY).GetVersionString
    get_version.restype = ctypes.c_char_p
    release = get_version().decode()
    assert release.split("-")[0] == os.environ["PHREEQPY_TEST_VERSION"]
