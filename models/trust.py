from dataclasses import dataclass, field
from .enums import TrustType, TrustDirection


@dataclass
class Trust:
    domain_a: str
    domain_b: str
    type: TrustType = TrustType.FOREST
    direction: TrustDirection = TrustDirection.TWO_WAY
    transitive: bool = True

    def to_dict(self) -> dict:
        return {
            "domain_a": self.domain_a,
            "domain_b": self.domain_b,
            "type": self.type.value,
            "direction": self.direction.value,
            "transitive": self.transitive,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Trust":
        return cls(
            domain_a=data.get("domain_a", ""),
            domain_b=data.get("domain_b", ""),
            type=TrustType(data.get("type", "forest")),
            direction=TrustDirection(data.get("direction", "two-way")),
            transitive=data.get("transitive", True),
        )
