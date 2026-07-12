from enum import Enum


class FunctionalLevel(Enum):
    WINDOWS_2016 = "Windows Server 2016"
    WINDOWS_2019 = "Windows Server 2019"
    WINDOWS_2022 = "Windows Server 2022"
    SAMBA = "Samba"


class DomainType(Enum):
    ROOT = "root"
    CHILD = "child"
    TREE_ROOT = "tree-root"


class DcType(Enum):
    PRIMARY = "primary"
    ADDITIONAL = "additional"


class OSWindows(Enum):
    WIN_10 = "Windows 10"
    WIN_11 = "Windows 11"
    WIN_SERVER_2016_GUI = "Windows Server 2016 GUI"
    WIN_SERVER_2016_CORE = "Windows Server 2016 Core"
    WIN_SERVER_2019_GUI = "Windows Server 2019 GUI"
    WIN_SERVER_2022_GUI = "Windows Server 2022 GUI"
    WIN_SERVER_2019_CORE = "Windows Server 2019 Core"
    WIN_SERVER_2022_CORE = "Windows Server 2022 Core"


class OSLinux(Enum):
    SAMBA_AD_DC = "Linux (Samba AD DC)"
    SSSD = "Linux (SSSD)"
    WINBIND = "Linux (Winbind)"


class TrustType(Enum):
    PARENT_CHILD = "parent-child"
    FOREST = "forest"
    EXTERNAL = "external"
    SHORTCUT = "shortcut"


class TrustDirection(Enum):
    TWO_WAY = "two-way"
    INBOUND = "inbound"
    OUTBOUND = "outbound"


ALL_WINDOWS_OS = tuple(e.value for e in OSWindows)
ALL_LINUX_OS = tuple(e.value for e in OSLinux)

WINDOWS_CLIENT_OS = (OSWindows.WIN_10.value, OSWindows.WIN_11.value)
LINUX_CLIENT_OS = (OSLinux.SSSD.value, OSLinux.WINBIND.value)
CLIENT_OS = WINDOWS_CLIENT_OS + tuple(
    e.value for e in OSWindows
    if e.value not in WINDOWS_CLIENT_OS
) + LINUX_CLIENT_OS

WINDOWS_SERVER_DC_OS = tuple(
    v for v in OSWindows
    if "Server" in v.value
)
LINUX_DC_OS = (OSLinux.SAMBA_AD_DC.value,)

ALL_DC_OS = WINDOWS_SERVER_DC_OS + LINUX_DC_OS
