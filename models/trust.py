from dataclasses import dataclass, field


@dataclass
class Trust:
    domain_a: str
    domain_b: str
    type: str = "forest"
    direction: str = "two-way"
    transitive: bool = True

    def to_dict(self) -> dict:
        return {
            "domain_a": self.domain_a,
            "domain_b": self.domain_b,
            "type": self.type,
            "direction": self.direction,
            "transitive": self.transitive,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Trust":
        return cls(
            domain_a=data["domain_a"],
            domain_b=data["domain_b"],
            type=data.get("type", "forest"),
            direction=data.get("direction", "two-way"),
            transitive=data.get("transitive", True),
        )
