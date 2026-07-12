from dataclasses import dataclass, field
import ipaddress


@dataclass
class Subnet:
    cidr: str
    id: str = ""
    site: str = ""
    gateway: str = ""

    def __post_init__(self):
        ipaddress.ip_network(self.cidr, strict=False)

    def contains_ip(self, ip_str: str) -> bool:
        try:
            network = ipaddress.ip_network(self.cidr, strict=False)
            addr = ipaddress.ip_address(ip_str)
            return addr in network
        except ValueError:
            return False

    def to_dict(self) -> dict:
        d = {"id": self.id, "cidr": self.cidr}
        if self.site:
            d["site"] = self.site
        if self.gateway:
            d["gateway"] = self.gateway
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "Subnet":
        return cls(
            id=data.get("id", ""),
            cidr=data["cidr"],
            site=data.get("site", ""),
            gateway=data.get("gateway", ""),
        )
