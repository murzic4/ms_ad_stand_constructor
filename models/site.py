from dataclasses import dataclass, field


@dataclass
class Site:
    name: str
    forest_id: str = ""

    def to_dict(self) -> dict:
        return {"name": self.name}

    @classmethod
    def from_dict(cls, data: dict, forest_id: str = "") -> "Site":
        return cls(name=data["name"], forest_id=forest_id)
