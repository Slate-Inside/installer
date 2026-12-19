# SPDX-License-Identifier: GPL-3.0-or-later
import os
import shutil

import pytest

GIB = 2**30
# the disk images are sparse: only the blocks a test really writes count
MIN_FREE_BYTES = int(os.environ.get("SLATE_TEST_MIN_FREE_GB", "3")) * GIB
MAX_WRITTEN_BYTES = int(os.environ.get("SLATE_TEST_MAX_WRITTEN_GB", "1")) * GIB


def written_bytes(folder):
    total = 0
    for root, _dirs, files in os.walk(folder):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_blocks * 512
            except FileNotFoundError:
                pass
    return total


@pytest.fixture(autouse=True)
def disk_room(tmp_path):
    free = shutil.disk_usage(tmp_path).free
    if free < MIN_FREE_BYTES:
        pytest.fail(f"only {free / GIB:.1f}G free under {tmp_path}: not starting a test that writes disk images")
    yield
    written = written_bytes(tmp_path)
    assert written <= MAX_WRITTEN_BYTES, f"the test wrote {written / GIB:.1f}G under {tmp_path}"


@pytest.fixture(autouse=True)
def look_dir_of_the_test(tmp_path, monkeypatch):
    # the probe mounts other systems' volumes under root's folder in /run
    monkeypatch.setenv("SLATE_LOOK_DIR", str(tmp_path / "look"))
