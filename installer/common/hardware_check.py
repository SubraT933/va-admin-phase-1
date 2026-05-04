"""
Installer — Hardware Check
──────────────────────────
Step 1-2 of the installer flow.
Reads RAM, CPU, GPU, OS version. Blocks install if below minimum spec.

Owner: DevOps Engineer
Phase: 9 (Weeks 28-29)
"""

import platform
import psutil
from dataclasses import dataclass


@dataclass
class HardwareProfile:
    os_name: str
    os_version: str
    cpu_name: str
    cpu_cores: int
    ram_gb: float
    disk_free_gb: float
    gpu_available: bool
    gpu_name: str | None
    meets_minimum: bool
    recommended_model: str


MINIMUM_REQUIREMENTS = {
    "ram_gb": 16,
    "disk_free_gb": 15,
    "os_windows_min": "10",
    "os_macos_min": "12",
}


def detect_hardware() -> HardwareProfile:
    """Detect hardware and check against minimum requirements."""
    ram_gb = psutil.virtual_memory().total / (1024**3)
    disk_free_gb = psutil.disk_usage("/").free / (1024**3)

    profile = HardwareProfile(
        os_name=platform.system(),
        os_version=platform.version(),
        cpu_name=platform.processor(),
        cpu_cores=psutil.cpu_count(logical=False) or 1,
        ram_gb=round(ram_gb, 1),
        disk_free_gb=round(disk_free_gb, 1),
        gpu_available=False,  # TODO: Detect NVIDIA/Apple Neural Engine
        gpu_name=None,
        meets_minimum=ram_gb >= MINIMUM_REQUIREMENTS["ram_gb"]
            and disk_free_gb >= MINIMUM_REQUIREMENTS["disk_free_gb"],
        recommended_model="llama3.2:3b" if ram_gb >= 16 else "phi3:mini",
    )
    return profile
