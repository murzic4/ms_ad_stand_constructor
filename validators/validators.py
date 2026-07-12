from dataclasses import dataclass, field
from models.config import StandConfig
from models.forest import Forest, Domain
from models.dc import DomainController
from models.computer import Computer
from models.trust import Trust
from models.enums import TrustType


@dataclass
class ValidationMessage:
    level: str  # "error" or "warning"
    message: str
    object_type: str = ""
    object_name: str = ""


@dataclass
class ValidationResult:
    valid: bool = True
    messages: list[ValidationMessage] = field(default_factory=list)

    def add_error(self, msg: str, obj_type: str = "", obj_name: str = ""):
        self.valid = False
        self.messages.append(ValidationMessage("error", msg, obj_type, obj_name))

    def add_warning(self, msg: str, obj_type: str = "", obj_name: str = ""):
        self.messages.append(ValidationMessage("warning", msg, obj_type, obj_name))


class Validator:
    def __init__(self, config: StandConfig):
        self.config = config

    def validate_all(self) -> ValidationResult:
        result = ValidationResult()
        self._validate_forests(result)
        self._validate_subnets(result)
        self._validate_dc_ips(result)
        self._validate_dc_subnets(result)
        self._validate_trusts(result)
        return result

    def _validate_forests(self, result: ValidationResult):
        forest_root_domains = []
        for forest in self.config.forests:
            root = forest.root_domain
            if root is None:
                result.add_error(
                    f"Лес '{forest.name}' не имеет корневого домена",
                    "Forest", forest.name,
                )
            else:
                forest_root_domains.append((forest.name, root.name))

        # Check for duplicate root domains
        seen_roots = set()
        for fname, root_name in forest_root_domains:
            if root_name in seen_roots:
                result.add_error(
                    f"Два леса с корневым доменом '{root_name}'",
                    "Forest", fname,
                )
            seen_roots.add(root_name)

    def _validate_subnets(self, result: ValidationResult):
        seen_cidrs = set()
        for subnet in self.config.subnets:
            if subnet.cidr in seen_cidrs:
                result.add_error(
                    f"Дублирование подсети '{subnet.cidr}'",
                    "Subnet", subnet.cidr,
                )
            seen_cidrs.add(subnet.cidr)

    def _validate_dc_ips(self, result: ValidationResult):
        ip_map: dict[str, list[str]] = {}
        for forest in self.config.forests:
            for domain in forest.domains:
                for dc in domain.domain_controllers:
                    if dc.ip:
                        key = dc.ip
                        if key not in ip_map:
                            ip_map[key] = []
                        ip_map[key].append(f"{dc.name} ({domain.name})")

        for ip, owners in ip_map.items():
            if len(owners) > 1:
                result.add_error(
                    f"Конфликт IP-адреса '{ip}': {', '.join(owners)}",
                    "DC", "",
                )

    def _validate_dc_subnets(self, result: ValidationResult):
        for forest in self.config.forests:
            for domain in forest.domains:
                for dc in domain.domain_controllers:
                    if dc.subnet_id and dc.ip:
                        subnet = self.config.find_subnet_by_id(dc.subnet_id)
                        if subnet:
                            ip_base = dc.ip.split("/")[0] if "/" in dc.ip else dc.ip
                            if not subnet.contains_ip(ip_base):
                                result.add_warning(
                                    f"IP '{dc.ip}' DC '{dc.name}' не принадлежит подсети '{subnet.cidr}'",
                                    "DC", dc.name,
                                )

    def _validate_trusts(self, result: ValidationResult):
        seen_pairs = set()
        for trust in self.config.trusts:
            pair = tuple(sorted([trust.domain_a, trust.domain_b]))
            if pair in seen_pairs:
                result.add_error(
                    f"Дублирование доверия между '{trust.domain_a}' и '{trust.domain_b}'",
                    "Trust", "",
                )
            seen_pairs.add(pair)

            # Parent-child validation
            if trust.type == TrustType.PARENT_CHILD:
                forest_a, domain_a = self._find_domain_q(trust.domain_a)
                forest_b, domain_b = self._find_domain_q(trust.domain_b)
                if domain_a and domain_b:
                    is_parent_child = (
                        (domain_a.type == "child" and domain_a.parent == domain_b.name) or
                        (domain_b.type == "child" and domain_b.parent == domain_a.name)
                    )
                    if not is_parent_child:
                        result.add_error(
                            f"Parent-Child доверие '{trust.domain_a}' -> '{trust.domain_b}' некорректно",
                            "Trust", "",
                        )

            # Forest trust validation
            if trust.type == TrustType.FOREST:
                forest_a, domain_a = self._find_domain_q(trust.domain_a)
                forest_b, domain_b = self._find_domain_q(trust.domain_b)
                if domain_a and domain_a.type != "root":
                    result.add_error(
                        f"Forest trust: '{trust.domain_a}' не является корневым доменом",
                        "Trust", "",
                    )
                if domain_b and domain_b.type != "root":
                    result.add_error(
                        f"Forest trust: '{trust.domain_b}' не является корневым доменом",
                        "Trust", "",
                    )

    def _parse_qualified(self, qualified: str) -> tuple[str, str]:
        # New format: domain.name(forest.name)
        parts = qualified.rsplit("(", 1)
        if len(parts) == 2 and parts[1].endswith(")"):
            return parts[1][:-1], parts[0]
        # Legacy format: forest:domain
        parts = qualified.split(":", 1)
        if len(parts) == 2:
            return parts[0], parts[1]
        return "", qualified

    def _find_domain_q(self, qualified: str):
        forest_name, domain_name = self._parse_qualified(qualified)
        if forest_name:
            forest = self.config.find_forest(forest_name)
            if forest:
                for d in forest.domains:
                    if d.name == domain_name:
                        return forest, d
            return None, None
        return self.config.find_domain(qualified)
