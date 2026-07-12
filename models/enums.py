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


ALL_DC_OS = [e.value for e in OSWindows] + [e.value for e in OSLinux]
WINDOWS_SERVER_DC_OS = [
    "Windows Server 2016 GUI", "Windows Server 2016 Core",
    "Windows Server 2019 GUI", "Windows Server 2019 Core",
    "Windows Server 2022 GUI", "Windows Server 2022 Core",
]
WINDOWS_DC_OS = [e.value for e in OSWindows]
LINUX_DC_OS = ["Linux (Samba AD DC)"]
LINUX_CLIENT_OS = ["Linux (SSSD)", "Linux (Winbind)"]
CLIENT_OS = ["Windows 10", "Windows 11", "Windows Server 2019", "Windows Server 2022",
             "Linux (SSSD)", "Linux (Winbind)"]
