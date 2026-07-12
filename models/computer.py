from dataclasses import dataclass, field


@dataclass
class Computer:
    name: str
    os: str
    site: str = ""
    network_ref: str = ""
    dns: str = ""
    ip: str = ""
    subnet_id: str = ""
    gateway: str = ""
    domain_id: str = ""

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "os": self.os,
            "site": self.site,
            "network_ref": self.network_ref,
        }
        if self.dns:
            d["dns"] = self.dns
        if self.ip:
            d["ip"] = self.ip
        if self.subnet_id:
            d["subnet_id"] = self.subnet_id
        if self.gateway:
            d["gateway"] = self.gateway
        return d

    @classmethod
    def from_dict(cls, data: dict, domain_id: str = "") -> "Computer":
        return cls(
            name=data.get("name", ""),
            os=data.get("os", ""),
            site=data.get("site", ""),
            network_ref=data.get("network_ref", ""),
            dns=data.get("dns", ""),
            ip=data.get("ip", ""),
            subnet_id=data.get("subnet_id", ""),
            gateway=data.get("gateway", ""),
            domain_id=domain_id,
        )
