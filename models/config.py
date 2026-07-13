from __future__ import annotations
import ipaddress
from dataclasses import dataclass, field
from .forest import Forest
from .subnet import Subnet
from .trust import Trust
from .dc import DomainController
from .computer import Computer


@dataclass
class NetworkAddress:
    ip: str = ""
    subnet: str = ""


@dataclass
class DnsServer:
    ip: str = ""
    provided_by: str = ""


@dataclass
class StandConfig:
    version: str = "1.0"
    forests: list[Forest] = field(default_factory=list)
    subnets: list[Subnet] = field(default_factory=list)
    addresses: dict[str, NetworkAddress] = field(default_factory=dict)
    dns_servers: list[DnsServer] = field(default_factory=list)
    trusts: list[Trust] = field(default_factory=list)

    def find_forest(self, name: str) -> Forest | None:
        for f in self.forests:
            if f.name == name:
                return f
        return None

    def find_domain(self, name: str) -> tuple[Forest | None, Domain | None]:
        for forest in self.forests:
            for domain in forest.domains:
                if domain.name == name:
                    return forest, domain
        return None, None

    def get_dns_ips(self) -> list[str]:
        result = []
        for forest in self.forests:
            for domain in forest.domains:
                for dc in domain.domain_controllers:
                    if dc.dns_server and dc.ip:
                        result.append(dc.ip.split("/")[0])
        result.sort(key=lambda ip: ipaddress.ip_address(ip))
        return result

    def find_subnet(self, cidr: str) -> Subnet | None:
        for s in self.subnets:
            if s.cidr == cidr:
                return s
        return None

    def find_subnet_by_id(self, sid: str) -> Subnet | None:
        for s in self.subnets:
            if s.id == sid:
                return s
        return None

    def get_all_domain_names(self) -> list[str]:
        result = []
        for forest in self.forests:
            for domain in forest.domains:
                result.append(f"{domain.name}({forest.name})")
        return result

    def get_all_site_names(self) -> list[str]:
        result = []
        for forest in self.forests:
            result.extend(forest.sites)
        return result

    def get_sites_for_forest(self, forest_name: str) -> list[str]:
        forest = self.find_forest(forest_name)
        if forest:
            return forest.sites
        return []

    def auto_name(self, prefix: str, existing: list[str]) -> str:
        n = 1
        while f"{prefix}{n}" in existing:
            n += 1
        return f"{prefix}{n}"

    def suggest_next_ip(self, subnet_cidr: str) -> str:
        try:
            network = ipaddress.ip_network(subnet_cidr, strict=False)
        except ValueError:
            return ""
        used_ips = set(self.get_all_ips())
        for addr in self.addresses.values():
            try:
                used_ips.add(addr.ip.split("/")[0])
            except ValueError:
                pass
        for host in range(10, 255):
            candidate = str(network.network_address + host)
            if candidate not in used_ips:
                return f"{candidate}/{network.prefixlen}"
        return ""

    def get_all_ips(self) -> set[str]:
        ips: set[str] = set()
        for forest in self.forests:
            for domain in forest.domains:
                for dc in domain.domain_controllers:
                    if dc.ip:
                        ips.add(dc.ip.split("/")[0])
                for comp in domain.computers:
                    if comp.ip:
                        ips.add(comp.ip.split("/")[0])
        return ips

    def is_ip_available(self, ip_str: str) -> bool:
        base = ip_str.split("/")[0] if "/" in ip_str else ip_str
        return base not in self.get_all_ips()

    @staticmethod
    def make_subnet_id(cidr: str) -> str:
        return f"subnet-{cidr.replace('.', '-').replace('/', '-')}"

    def to_dict(self) -> dict:
        result = {"version": self.version}

        # Network section
        network: dict = {}
        if self.subnets:
            network["subnets"] = [s.to_dict() for s in self.subnets]
        if self.addresses:
            network["addresses"] = {
                k: {"ip": v.ip, "subnet": v.subnet} for k, v in self.addresses.items()
            }
        if self.dns_servers:
            network["dns_servers"] = [
                {"ip": ds.ip, "provided_by": ds.provided_by} for ds in self.dns_servers
            ]
        if network:
            result["network"] = network

        # Forests section
        if self.forests:
            result["forests"] = [f.to_dict() for f in self.forests]

        # Trusts section
        if self.trusts:
            result["trusts"] = [t.to_dict() for t in self.trusts]

        return result

    @classmethod
    def from_dict(cls, data: dict) -> "StandConfig":
        config = cls(version=data.get("version", "1.0"))

        # Network section
        network = data.get("network", {})
        config.subnets = [Subnet.from_dict(s) for s in network.get("subnets", [])]
        config.addresses = {
            k: NetworkAddress(ip=v.get("ip", ""), subnet=v.get("subnet", ""))
            for k, v in network.get("addresses", {}).items()
        }
        config.dns_servers = [
            DnsServer(ip=ds.get("ip", ""), provided_by=ds.get("provided_by", ""))
            for ds in network.get("dns_servers", [])
        ]

        # Forests section
        config.forests = [Forest.from_dict(f, forest_id=f["name"]) for f in data.get("forests", [])]

        # Trusts section
        config.trusts = [Trust.from_dict(t) for t in data.get("trusts", [])]

        return config
