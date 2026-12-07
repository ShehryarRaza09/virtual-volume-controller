import sys

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="pycaw / Windows Core Audio only")


def test_volume_controller_initializes_and_reads_volume():
    # Read-only: does not change the system volume.
    from src.volume_controller import VolumeController

    vc = VolumeController()
    level = vc.get_volume()
    assert 0.0 <= level <= 1.0
    assert isinstance(vc.is_muted(), (bool, int))
