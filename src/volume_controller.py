import sys
import logging
from typing import Optional
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

logger = logging.getLogger(__name__)

class VolumeController:
    def __init__(self):
        try:
            # Get audio devices
            devices = AudioUtilities.GetSpeakers()
            
            # Get the volume interface - the API differs between PyCaw versions
            if hasattr(devices, 'EndpointVolume'):
                # PyCaw >= 20240210: GetSpeakers() returns an AudioDevice wrapper
                self.volume = devices.EndpointVolume
            elif hasattr(devices, 'Activate'):
                # Older PyCaw: GetSpeakers() returns the raw IMMDevice
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self.volume = cast(interface, POINTER(IAudioEndpointVolume))
            else:
                interface = devices.GetInterface(IAudioEndpointVolume._iid_)
                self.volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            # Get volume range
            self.volume_range = self.volume.GetVolumeRange()
            self.min_volume = self.volume_range[0]
            self.max_volume = self.volume_range[1]
            logger.info(f"VolumeController initialized successfully. Range: {self.min_volume:.2f} to {self.max_volume:.2f}")
        except Exception as e:
            logger.error(f"Failed to initialize VolumeController: {e}")
            raise RuntimeError("Could not initialize audio system. Make sure PyCaw is installed and you're on Windows.")
    
    def set_volume(self, volume_level: float) -> bool:
        try:
            volume_level = max(0.0, min(1.0, volume_level))
            self.volume.SetMasterVolumeLevelScalar(volume_level, None)
            logger.debug(f"Volume set to {volume_level * 100:.1f}%")
            return True
        except Exception as e:
            logger.error(f"Failed to set volume: {e}")
            return False
    
    def get_volume(self) -> float:
        try:
            return self.volume.GetMasterVolumeLevelScalar()
        except Exception as e:
            logger.error(f"Failed to get volume: {e}")
            return 0.0
    
    def mute(self, mute: bool = True) -> bool:
        try:
            self.volume.SetMute(mute, None)
            status = "muted" if mute else "unmuted"
            logger.info(f"Audio {status}")
            return True
        except Exception as e:
            logger.error(f"Failed to set mute: {e}")
            return False
    
    def is_muted(self) -> bool:
        try:
            return self.volume.GetMute()
        except Exception as e:
            logger.error(f"Failed to check mute status: {e}")
            return False
    
    def increase_volume(self, step: float = 0.05) -> bool:
        current = self.get_volume()
        new_volume = min(1.0, current + step)
        return self.set_volume(new_volume)
    
    def decrease_volume(self, step: float = 0.05) -> bool:
        current = self.get_volume()
        new_volume = max(0.0, current - step)
        return self.set_volume(new_volume)
    
    def get_volume_info(self) -> dict:
        return {
            'volume_scalar': self.get_volume(),
            'volume_percent': int(self.get_volume() * 100),
            'muted': self.is_muted(),
            'min_volume': self.min_volume,
            'max_volume': self.max_volume
        }
