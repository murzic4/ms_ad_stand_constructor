from __future__ import annotations
from dataclasses import dataclass, field
from .dc import DomainController
from .computer import Computer


@dataclass
class Domain:
    name: str
    type: str = "root"
    parent: str = ""
    functional_level: str = ""
    domain_controllers: list[DomainController] = field(default_factory=list)
    computers: list[Computer] = field(default_factory=list)
    forest_id: str = ""
    id: str = ""

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "type": self.type,
            "domain_controllers": [dc.to_dict() for dc in self.domain_controllers],
            "computers": [c.to_dict() for c in self.computers],
        }
        if self.type == "child" and self.parent:
            d["parent"] = self.parent
        if self.functional_level:
            d["functional_level"] = self.functional_level
        return d

    @classmethod
    def from_dict(cls, data: dict, forest_id: str = "", domain_id: str = "") -> "Domain":
        domain = cls(
            name=data["name"],
            type=data.get("type", "root"),
            parent=data.get("parent", ""),
            functional_level=data.get("functional_level", ""),
            forest_id=forest_id,
            id=domain_id,
        )
        domain.domain_controllers = [
            DomainController.from_dict(dc, domain_id=domain_id or data["name"])
            for dc in data.get("domain_controllers", [])
        ]
        domain.computers = [
            Computer.from_dict(c, domain_id=domain_id or data["name"])
            for c in data.get("computers", [])
        ]
        return domain


@dataclass
class Forest:
    name: str
    functional_level: str = "Windows Server 2019"
    domains: list[Domain] = field(default_factory=list)
    sites: list[str] = field(default_factory=list)
    id: str = ""

    @property
    def root_domain(self) -> Domain | None:
        for d in self.domains:
            if d.type == "root":
                return d
        return None

    def all_dcs(self) -> list[DomainController]:
        result = []
        for domain in self.domains:
            result.extend(domain.domain_controllers)
        return result

    def has_domain(self, name: str) -> bool:
        return any(d.name == name for d in self.domains)

    def all_computers(self) -> list[Computer]:
        result = []
        for domain in self.domains:
            result.extend(domain.computers)
        return result

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "functional_level": self.functional_level,
            "sites": [{"name": s} for s in self.sites],
            "domains": [dom.to_dict() for dom in self.domains],
        }
        return d

    @classmethod
    def from_dict(cls, data: dict, forest_id: str = "") -> "Forest":
        forest = cls(
            name=data["name"],
            functional_level=data.get("functional_level", "Windows Server 2019"),
            id=forest_id,
        )
        forest.sites = [s["name"] if isinstance(s, dict) else s for s in data.get("sites", [])]
        forest.domains = [
            Domain.from_dict(d, forest_id=forest_id or data["name"], domain_id=d["name"])
            for d in data.get("domains", [])
        ]
        return forest
