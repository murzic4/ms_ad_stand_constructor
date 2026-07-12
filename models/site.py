from dataclasses import dataclass, field


@dataclass
class Site:
    name: str
    forest_id: str = ""

    def to_dict(self) -> dict:
        d = {"name": self.name}
        if self.forest_id:
            d["forest_id"] = self.forest_id
        return d

    @classmethod
    def from_dict(cls, data: dict, forest_id: str = "") -> "Site":
        return cls(name=data.get("name", ""), forest_id=forest_id)
