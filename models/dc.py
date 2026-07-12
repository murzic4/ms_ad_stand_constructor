from dataclasses import dataclass, field


@dataclass
class DomainController:
    name: str
    os: str
    site: str = ""
    network_ref: str = ""
    dns_server: bool = True
    dns_forwarder: str = ""
    dns: str = ""
    global_catalog: bool = True
    primary: bool = True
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
            "dns_server": self.dns_server,
            "global_catalog": self.global_catalog,
            "primary": self.primary,
        }
        if not self.dns_server and self.dns_forwarder:
            d["dns_forwarder"] = self.dns_forwarder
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
    def from_dict(cls, data: dict, domain_id: str = "") -> "DomainController":
        return cls(
            name=data.get("name", ""),
            os=data.get("os", ""),
            site=data.get("site", ""),
            network_ref=data.get("network_ref", ""),
            dns_server=data.get("dns_server", True),
            dns_forwarder=data.get("dns_forwarder", ""),
            dns=data.get("dns", ""),
            global_catalog=data.get("global_catalog", True),
            primary=data.get("primary", True),
            ip=data.get("ip", ""),
            subnet_id=data.get("subnet_id", ""),
            gateway=data.get("gateway", ""),
            domain_id=domain_id,
        )
