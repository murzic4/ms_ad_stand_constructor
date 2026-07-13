from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from models.config import StandConfig, NetworkAddress, DnsServer
from models.forest import Forest, Domain
from models.dc import DomainController
from models.computer import Computer
from models.site import Site
from models.subnet import Subnet
from models.trust import Trust
from storage.yaml_storage import load_from_file, save_to_file, load_from_string, save_to_string, StorageError
from validators.validators import Validator
from history.undo_redo import HistoryManager, HistoryAction
from .canvas import StandCanvas
from .toolbar import Toolbar
from .context_menu import ContextMenu
from .properties_panel import PropertiesPanel
from .dialogs import (ForestDialog, DomainDialog, DcDialog, ComputerDialog,
                      SiteDialog, SubnetDialog, TrustDialog, MoveDialog)


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Active Directory / Samba Stand Constructor")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)

        self.config = StandConfig()
        self.history = HistoryManager()

        self._create_ui()
        self._setup_callbacks()
        self._refresh_canvas()

    def _create_ui(self):
        # Main paned window
        self.main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_pane.pack(fill=tk.BOTH, expand=True)

        # Left: canvas area
        canvas_frame = ttk.Frame(self.main_pane)
        self.main_pane.add(canvas_frame, weight=3)

        # Toolbar
        self.toolbar = Toolbar(canvas_frame)
        self.toolbar.frame.pack(fill=tk.X)

        # Canvas
        self.canvas = StandCanvas(canvas_frame, self.config)

        # Right: properties panel
        props_frame = ttk.Frame(self.main_pane, width=280)
        self.main_pane.add(props_frame, weight=1)

        self.props_panel = PropertiesPanel(props_frame, self.config)

        # Status bar
        self.status_var = tk.StringVar(value="Готово")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var,
                                   relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        # Context menu
        self.context_menu = ContextMenu(self.root, self.config)

    def _setup_callbacks(self):
        # Toolbar
        self.toolbar.set_on_change({
            "undo": self._undo,
            "redo": self._redo,
            "toggle_forests": self._refresh_canvas,
            "toggle_dcs": self._refresh_canvas,
            "toggle_computers": self._refresh_canvas,
            "toggle_subnets": self._refresh_canvas,
            "toggle_trusts": self._refresh_canvas,
            "show_add_menu": self._show_add_menu,
        })

        # Canvas
        self.canvas.set_on_object_selected(self._on_object_selected)
        self.canvas.set_on_object_moved(self._on_object_moved)
        self.canvas.set_on_context_menu(self._on_context_menu)
        self.canvas.set_on_action_button(self._on_action_button)

        # Context menu actions
        self.context_menu.register("create_forest", self._create_forest)
        self.context_menu.register("add_child_domain", self._add_child_domain)
        self.context_menu.register("add_treeroot_domain", self._add_treeroot_domain)
        self.context_menu.register("add_child_domain_for", self._add_child_domain_for)
        self.context_menu.register("add_treeroot_domain_for", self._add_treeroot_domain_for)
        self.context_menu.register("create_site", self._create_site)
        self.context_menu.register("delete_forest", self._delete_forest)
        self.context_menu.register("add_dc", self._add_dc)
        self.context_menu.register("add_computer", self._add_computer)
        self.context_menu.register("create_trust", self._create_trust)
        self.context_menu.register("delete_domain", self._delete_domain)
        self.context_menu.register("dc_properties", self._dc_properties)
        self.context_menu.register("comp_properties", self._comp_properties)
        self.context_menu.register("move_dc_to_site", self._move_dc_to_site)
        self.context_menu.register("move_dc_to_subnet", self._move_dc_to_subnet)
        self.context_menu.register("move_comp_to_site", self._move_comp_to_site)
        self.context_menu.register("move_comp_to_subnet", self._move_comp_to_subnet)
        self.context_menu.register("delete_dc", self._delete_dc)
        self.context_menu.register("delete_computer", self._delete_computer)
        self.context_menu.register("delete_trust", self._delete_trust)
        self.context_menu.register("create_subnet", self._create_subnet)
        self.context_menu.register("import_yaml", self._import_yaml)
        self.context_menu.register("export_yaml", self._export_yaml)

        # History
        self.history.set_on_change(self._update_undo_redo)

    def _refresh_canvas(self):
        layers = self.toolbar.get_layers()
        self.canvas.set_layer_visibility(**layers)
        self.canvas.refresh()

    def _update_undo_redo(self):
        self.toolbar.update_undo_redo(
            self.history.can_undo,
            self.history.can_redo,
            self.history.undo_description or "",
            self.history.redo_description or "",
        )

    def _set_status(self, msg: str):
        self.status_var.set(msg)

    def _validate(self) -> bool:
        validator = Validator(self.config)
        result = validator.validate_all()
        if not result.valid:
            errors = [m.message for m in result.messages if m.level == "error"]
            if errors:
                self._set_status(f"Ошибки: {'; '.join(errors)}")
                return False
        warnings = [m.message for m in result.messages if m.level == "warning"]
        if warnings:
            self._set_status(f"Предупреждения: {'; '.join(warnings)}")
        else:
            self._set_status("Готово")
        return True

    def _execute_and_refresh(self, action: HistoryAction):
        self.history.execute(action)
        self._refresh_canvas()
        self._validate()

    # --- Object selection and movement ---

    def _on_object_selected(self, obj_id: str, obj_type: str):
        self.props_panel.show_object(obj_id, obj_type)

    def _on_object_moved(self, obj_id: str, x: int, y: int):
        # Find the nearest site/subnet and update accordingly
        pass

    def _on_context_menu(self, event: tk.Event, obj_id: str | None):
        self.context_menu.show(event, obj_id)

    def _on_action_button(self, action_id: str):
        # Format: action_child_{forest.name}_{domain.name} or action_treeroot_{forest.name}_{domain.name}
        parts = action_id.split("_", 2)
        if len(parts) < 3:
            return
        action = parts[1]  # "child" or "treeroot"
        remainder = parts[2]  # "{forest.name}_{domain.name}"
        
        # Split forest.name and domain.name - find the underscore separating them
        underscore_idx = remainder.find("_")
        if underscore_idx == -1:
            return
        forest_name = remainder[:underscore_idx]
        domain_name = remainder[underscore_idx + 1:]

        if action == "child":
            self._add_child_domain_for(domain_name, forest_name)
        elif action == "treeroot":
            self._add_treeroot_domain_for(domain_name, forest_name)

    # --- Add menu ---

    def _show_add_menu(self):
        menu = self.context_menu.build_empty_menu()
        menu.tk_popup(self.root.winfo_rootx() + 100, self.root.winfo_rooty() + 50)

    # --- Undo/Redo ---

    def _undo(self):
        desc = self.history.undo()
        if desc:
            self._refresh_canvas()
            self._set_status(f"Отменено: {desc}")

    def _redo(self):
        desc = self.history.redo()
        if desc:
            self._refresh_canvas()
            self._set_status(f"Повторено: {desc}")

    # --- Create forest ---

    def _create_forest(self):
        ForestDialog(self.root, self.config, callback=self._on_forest_created)

    def _on_forest_created(self, data: dict):
        forest_name = data["domain_name"]
        subnet_cidr = data["subnet_cidr"]
        site_name = data["site"]

        # Check if subnet exists
        existing_subnets = [s.cidr for s in self.config.subnets]

        def execute():
            # Create forest
            forest = Forest(name=forest_name, functional_level=data["functional_level"])
            forest.sites = [site_name]

            # Create root domain
            domain = Domain(name=forest_name, type="root", forest_id=forest_name)
            domain.functional_level = data["functional_level"]

            # Create subnet if needed
            subnet_id = StandConfig.make_subnet_id(subnet_cidr)
            if subnet_cidr not in existing_subnets:
                subnet = Subnet(cidr=subnet_cidr, id=subnet_id, site=site_name)
                self.config.subnets.append(subnet)

            # Create DC
            dc = DomainController(
                name=data.get("dc_name", self.config.auto_name("DC", self._get_all_dc_names())),
                os=data["os"],
                site=site_name,
                network_ref="",
                dns_server=data["dns_server"],
                dns=data.get("dns", ""),
                global_catalog=True,
                primary=True,
                ip=data["ip"],
                subnet_id=subnet_id,
                gateway=data.get("gateway", ""),
                domain_id=forest_name,
            )

            # Add address
            ip_base = data["ip"].split("/")[0] if "/" in data["ip"] else data["ip"]
            self.config.addresses[dc.name] = NetworkAddress(ip=data["ip"], subnet=subnet_id)

            # Add DNS server if needed
            if data["dns_server"]:
                self.config.dns_servers.append(DnsServer(ip=ip_base, provided_by=dc.name))

            domain.domain_controllers = [dc]
            forest.domains = [domain]
            self.config.forests.append(forest)

        def undo():
            self.config.forests = [f for f in self.config.forests if f.name != forest_name]
            # Clean up subnet, addresses, dns
            if subnet_cidr not in existing_subnets:
                self.config.subnets = [s for s in self.config.subnets if s.cidr != subnet_cidr]

        action = HistoryAction(
            description=f"Создать лес {forest_name}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Add child domain ---

    def _add_child_domain(self, forest_name: str = ""):
        DomainDialog(self.root, self.config, forest_name,
                    callback=self._on_child_domain_created)

    def _add_treeroot_domain(self, forest_name: str = ""):
        DomainDialog(self.root, self.config, forest_name,
                    domain_type="tree-root",
                    callback=self._on_child_domain_created)

    def _add_child_domain_for(self, domain_name: str, forest_name: str = ""):
        if not forest_name:
            for f in self.config.forests:
                for d in f.domains:
                    if d.name == domain_name:
                        forest_name = f.name
                        break
                if forest_name:
                    break
        DomainDialog(self.root, self.config, forest_name,
                    parent_domain=domain_name,
                    callback=self._on_child_domain_created)

    def _add_treeroot_domain_for(self, domain_name: str, forest_name: str = ""):
        if not forest_name:
            for f in self.config.forests:
                for d in f.domains:
                    if d.name == domain_name:
                        forest_name = f.name
                        break
                if forest_name:
                    break
        DomainDialog(self.root, self.config, forest_name,
                    domain_type="tree-root",
                    parent_domain=domain_name,
                    callback=self._on_child_domain_created)

    def _on_child_domain_created(self, data: dict):
        forest_name = data["forest_name"]
        domain_name = data["domain_name"]
        subnet_cidr = data["subnet_cidr"]

        def execute():
            forest = self.config.find_forest(forest_name)
            if not forest:
                return

            site_name = data.get("site", "")
            if site_name and site_name not in forest.sites:
                forest.sites.append(site_name)

            # Create domain
            domain_type = data.get("domain_type", "child")
            domain = Domain(
                name=domain_name, type=domain_type, parent=data["parent_domain"],
                forest_id=forest_name,
            )

            # Create subnet if needed
            subnet_id = StandConfig.make_subnet_id(subnet_cidr)
            existing_cidrs = [s.cidr for s in self.config.subnets]
            if subnet_cidr not in existing_cidrs:
                self.config.subnets.append(
                    Subnet(cidr=subnet_cidr, id=subnet_id, site=data["site"])
                )

            # Create DC
            dc = DomainController(
                name=data.get("dc_name", self.config.auto_name("DC", self._get_all_dc_names())),
                os=data["os"],
                site=data["site"],
                dns_server=data["dns_server"],
                dns=data.get("dns", ""),
                global_catalog=True,
                primary=True,
                ip=data["ip"],
                subnet_id=subnet_id,
                domain_id=domain_name,
            )
            self.config.addresses[dc.name] = NetworkAddress(ip=data["ip"], subnet=subnet_id)
            if data["dns_server"]:
                ip_base = data["ip"].split("/")[0] if "/" in data["ip"] else data["ip"]
                self.config.dns_servers.append(DnsServer(ip=ip_base, provided_by=dc.name))
            domain.domain_controllers = [dc]
            forest.domains.append(domain)

        def undo():
            forest = self.config.find_forest(forest_name)
            if forest:
                forest.domains = [d for d in forest.domains if d.name != domain_name]

        action = HistoryAction(
            description=f"Добавить домен {domain_name}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Add DC ---

    def _add_dc(self, domain_name: str = ""):
        DcDialog(self.root, self.config, domain_name,
                callback=self._on_dc_created)

    def _on_dc_created(self, data: dict):
        domain_name = data["domain_name"]
        subnet_cidr = data.get("subnet_cidr", "")

        def execute():
            forest, domain = self.config.find_domain(domain_name)
            if not domain:
                return

            site_name = data.get("site", "")
            if site_name and site_name not in forest.sites:
                forest.sites.append(site_name)

            # Create subnet if needed
            subnet_id = ""
            if subnet_cidr:
                subnet_id = StandConfig.make_subnet_id(subnet_cidr)
                existing_cidrs = [s.cidr for s in self.config.subnets]
                if subnet_cidr not in existing_cidrs:
                    self.config.subnets.append(
                        Subnet(cidr=subnet_cidr, id=subnet_id, site=data.get("site", ""))
                    )

            # Check if this is first DC
            is_first = len(domain.domain_controllers) == 0

            dc = DomainController(
                name=data.get("name", self.config.auto_name("DC", self._get_all_dc_names())),
                os=data["os"],
                site=data.get("site", ""),
                dns_server=data["dns_server"],
                dns=data.get("dns", ""),
                global_catalog=data.get("global_catalog", True) if is_first else data.get("global_catalog", False),
                primary=is_first,
                ip=data["ip"],
                subnet_id=subnet_id,
                gateway=data.get("gateway", ""),
                domain_id=domain_name,
            )
            self.config.addresses[dc.name] = NetworkAddress(ip=data["ip"], subnet=subnet_id)
            if data["dns_server"]:
                ip_base = data["ip"].split("/")[0] if "/" in data["ip"] else data["ip"]
                self.config.dns_servers.append(DnsServer(ip=ip_base, provided_by=dc.name))
            domain.domain_controllers.append(dc)

        def undo():
            forest, domain = self.config.find_domain(domain_name)
            if domain:
                # Remove the last added DC
                if domain.domain_controllers:
                    domain.domain_controllers.pop()

        action = HistoryAction(
            description=f"Добавить DC в {domain_name}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Add computer ---

    def _add_computer(self, domain_name: str = ""):
        ComputerDialog(self.root, self.config, domain_name,
                      callback=self._on_computer_created)

    def _on_computer_created(self, data: dict):
        domain_name = data["domain_name"]
        subnet_cidr = data.get("subnet_cidr", "")

        def execute():
            forest, domain = self.config.find_domain(domain_name)
            if not domain:
                return

            site_name = data.get("site", "")
            if site_name and site_name not in forest.sites:
                forest.sites.append(site_name)

            subnet_id = ""
            if subnet_cidr:
                subnet_id = StandConfig.make_subnet_id(subnet_cidr)
                existing_cidrs = [s.cidr for s in self.config.subnets]
                if subnet_cidr not in existing_cidrs:
                    self.config.subnets.append(
                        Subnet(cidr=subnet_cidr, id=subnet_id, site=data.get("site", ""))
                    )

            comp = Computer(
                name=data["name"],
                os=data["os"],
                site=data.get("site", ""),
                dns=data.get("dns", ""),
                ip=data.get("ip", ""),
                subnet_id=subnet_id,
                gateway=data.get("gateway", ""),
                domain_id=domain_name,
            )
            if data.get("ip"):
                self.config.addresses[comp.name] = NetworkAddress(
                    ip=data["ip"], subnet=subnet_id
                )
            domain.computers.append(comp)

        def undo():
            forest, domain = self.config.find_domain(domain_name)
            if domain:
                domain.computers = [c for c in domain.computers if c.name != data["name"]]

        action = HistoryAction(
            description=f"Добавить компьютер {data['name']}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Create site ---

    def _create_site(self, forest_name: str = ""):
        SiteDialog(self.root, self.config, forest_name,
                  callback=self._on_site_created)

    def _on_site_created(self, data: dict):
        forest_name = data["forest_name"]
        site_name = data["site_name"]

        def execute():
            forest = self.config.find_forest(forest_name)
            if forest and site_name not in forest.sites:
                forest.sites.append(site_name)

        def undo():
            forest = self.config.find_forest(forest_name)
            if forest:
                forest.sites = [s for s in forest.sites if s != site_name]

        action = HistoryAction(
            description=f"Создать сайт {site_name}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Create subnet ---

    def _create_subnet(self):
        SubnetDialog(self.root, self.config, callback=self._on_subnet_created)

    def _on_subnet_created(self, data: dict):
        def execute():
            existing = [s.cidr for s in self.config.subnets]
            if data["cidr"] not in existing:
                self.config.subnets.append(Subnet(
                    cidr=data["cidr"], id=data["id"],
                    site=data.get("site", ""), gateway=data.get("gateway", ""),
                ))

        def undo():
            self.config.subnets = [s for s in self.config.subnets if s.cidr != data["cidr"]]

        action = HistoryAction(
            description=f"Создать подсеть {data['cidr']}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Create trust ---

    def _create_trust(self, domain_name: str = ""):
        TrustDialog(self.root, self.config, domain_name,
                   callback=self._on_trust_created)

    def _on_trust_created(self, data: dict):
        from models.enums import TrustType, TrustDirection
        def execute():
            self.config.trusts.append(Trust(
                domain_a=data["domain_a"],
                domain_b=data["domain_b"],
                type=TrustType(data["type"]),
                direction=TrustDirection(data["direction"]),
                transitive=data["transitive"],
            ))

        def undo():
            self.config.trusts = [
                t for t in self.config.trusts
                if not (t.domain_a == data["domain_a"] and t.domain_b == data["domain_b"])
            ]

        action = HistoryAction(
            description=f"Создать доверие {data['domain_a']} <-> {data['domain_b']}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Delete operations ---

    def _delete_forest(self, forest_name: str):
        if not messagebox.askyesno("Подтверждение", f"Удалить лес '{forest_name}'?"):
            return

        forest = self.config.find_forest(forest_name)
        if not forest:
            return

        forest_data = forest.to_dict()
        forest_idx = self.config.forests.index(forest)

        def execute():
            self.config.forests = [f for f in self.config.forests if f.name != forest_name]
            self.config.trusts = [
                t for t in self.config.trusts
                if not (t.domain_a.endswith(f"({forest_name})") or t.domain_b.endswith(f"({forest_name})")
                        or t.domain_a.startswith(f"{forest_name}:") or t.domain_b.startswith(f"{forest_name}:"))
            ]

        def undo():
            restored = Forest.from_dict(forest_data, forest_id=forest_name)
            self.config.forests.insert(forest_idx, restored)

        action = HistoryAction(
            description=f"Удалить лес {forest_name}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    def _delete_domain(self, domain_name: str):
        if not messagebox.askyesno("Подтверждение", f"Удалить домен '{domain_name}'?"):
            return

        forest, domain = self.config.find_domain(domain_name)
        if not domain:
            return

        domain_data = domain.to_dict()
        domain_idx = forest.domains.index(domain)

        def execute():
            forest.domains = [d for d in forest.domains if d.name != domain_name]
            qualified = f"{domain_name}({forest.name})"
            self.config.trusts = [
                t for t in self.config.trusts
                if t.domain_a != qualified and t.domain_b != qualified
            ]

        def undo():
            restored = Domain.from_dict(domain_data, forest_id=forest.name, domain_id=domain_name)
            forest.domains.insert(domain_idx, restored)

        action = HistoryAction(
            description=f"Удалить домен {domain_name}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    def _delete_dc(self, dc_name: str):
        if not messagebox.askyesno("Подтверждение", f"Удалить контроллер '{dc_name}'?"):
            return

        for forest in self.config.forests:
            for domain in forest.domains:
                for i, dc in enumerate(domain.domain_controllers):
                    if dc.name == dc_name:
                        dc_data = dc.to_dict()
                        domain_idx = forest.domains.index(domain)

                        def execute(domain=domain):
                            domain.domain_controllers = [
                                d for d in domain.domain_controllers if d.name != dc_name
                            ]

                        def undo(domain=domain, i=i, dc_data=dc_data):
                            restored = DomainController.from_dict(dc_data, domain_id=domain.name)
                            domain.domain_controllers.insert(i, restored)

                        action = HistoryAction(
                            description=f"Удалить DC {dc_name}",
                            execute_fn=execute,
                            undo_fn=undo,
                        )
                        self._execute_and_refresh(action)
                        return

    def _delete_computer(self, comp_name: str):
        if not messagebox.askyesno("Подтверждение", f"Удалить компьютер '{comp_name}'?"):
            return

        for forest in self.config.forests:
            for domain in forest.domains:
                for i, comp in enumerate(domain.computers):
                    if comp.name == comp_name:
                        comp_data = comp.to_dict()

                        def execute(domain=domain):
                            domain.computers = [
                                c for c in domain.computers if c.name != comp_name
                            ]

                        def undo(domain=domain, i=i, comp_data=comp_data):
                            restored = Computer.from_dict(comp_data, domain_id=domain.name)
                            domain.computers.insert(i, restored)

                        action = HistoryAction(
                            description=f"Удалить компьютер {comp_name}",
                            execute_fn=execute,
                            undo_fn=undo,
                        )
                        self._execute_and_refresh(action)
                        return

    # --- Delete trust ---

    def _delete_trust(self, trust_idx: int):
        if trust_idx >= len(self.config.trusts):
            return
        trust = self.config.trusts[trust_idx]
        if not messagebox.askyesno("Подтверждение",
                                   f"Удалить доверие {trust.domain_a} <-> {trust.domain_b}?"):
            return

        trust_data = trust.to_dict()

        def execute():
            self.config.trusts.pop(trust_idx)

        def undo():
            restored = Trust.from_dict(trust_data)
            self.config.trusts.insert(trust_idx, restored)

        action = HistoryAction(
            description=f"Удалить доверие {trust.domain_a} <-> {trust.domain_b}",
            execute_fn=execute,
            undo_fn=undo,
        )
        self._execute_and_refresh(action)

    # --- Properties ---

    def _dc_properties(self, dc_name: str):
        self.props_panel.show_object(f"dc_{dc_name}", "dc")

    def _comp_properties(self, comp_name: str):
        self.props_panel.show_object(f"comp_{comp_name}", "comp")

    # --- Move operations ---

    def _move_dc_to_site(self, dc_name: str):
        all_sites = self.config.get_all_site_names()
        if not all_sites:
            messagebox.showinfo("Информация", "Нет доступных сайтов")
            return

        MoveDialog(self.root, self.config,
                  title=f"Переместить {dc_name} в сайт",
                  label="Выберите сайт:", options=all_sites,
                  callback=lambda site: self._do_move_dc_to_site(dc_name, site))

    def _do_move_dc_to_site(self, dc_name: str, new_site: str):
        for forest in self.config.forests:
            for domain in forest.domains:
                for dc in domain.domain_controllers:
                    if dc.name == dc_name:
                        old_site = dc.site

                        def execute(dc=dc):
                            dc.site = new_site

                        def undo(dc=dc):
                            dc.site = old_site

                        action = HistoryAction(
                            description=f"Переместить {dc_name} в сайт {new_site}",
                            execute_fn=execute,
                            undo_fn=undo,
                        )
                        self._execute_and_refresh(action)
                        return

    def _move_dc_to_subnet(self, dc_name: str):
        subnets = [s.cidr for s in self.config.subnets]
        if not subnets:
            messagebox.showinfo("Информация", "Нет доступных подсетей")
            return

        MoveDialog(self.root, self.config,
                  title=f"Переместить {dc_name} в подсеть",
                  label="Выберите подсеть:", options=subnets,
                  callback=lambda cidr: self._do_move_dc_to_subnet(dc_name, cidr))

    def _do_move_dc_to_subnet(self, dc_name: str, new_cidr: str):
        for forest in self.config.forests:
            for domain in forest.domains:
                for dc in domain.domain_controllers:
                    if dc.name == dc_name:
                        old_subnet = dc.subnet_id
                        new_subnet_id = StandConfig.make_subnet_id(new_cidr)

                        def execute(dc=dc):
                            dc.subnet_id = new_subnet_id

                        def undo(dc=dc):
                            dc.subnet_id = old_subnet

                        action = HistoryAction(
                            description=f"Переместить {dc_name} в подсеть {new_cidr}",
                            execute_fn=execute,
                            undo_fn=undo,
                        )
                        self._execute_and_refresh(action)
                        return

    def _move_comp_to_site(self, comp_name: str):
        all_sites = self.config.get_all_site_names()
        if not all_sites:
            messagebox.showinfo("Информация", "Нет доступных сайтов")
            return

        MoveDialog(self.root, self.config,
                  title=f"Переместить {comp_name} в сайт",
                  label="Выберите сайт:", options=all_sites,
                  callback=lambda site: self._do_move_comp_to_site(comp_name, site))

    def _do_move_comp_to_site(self, comp_name: str, new_site: str):
        for forest in self.config.forests:
            for domain in forest.domains:
                for comp in domain.computers:
                    if comp.name == comp_name:
                        old_site = comp.site

                        def execute(comp=comp):
                            comp.site = new_site

                        def undo(comp=comp):
                            comp.site = old_site

                        action = HistoryAction(
                            description=f"Переместить {comp_name} в сайт {new_site}",
                            execute_fn=execute,
                            undo_fn=undo,
                        )
                        self._execute_and_refresh(action)
                        return

    def _move_comp_to_subnet(self, comp_name: str):
        subnets = [s.cidr for s in self.config.subnets]
        if not subnets:
            messagebox.showinfo("Информация", "Нет доступных подсетей")
            return

        MoveDialog(self.root, self.config,
                  title=f"Переместить {comp_name} в подсеть",
                  label="Выберите подсеть:", options=subnets,
                  callback=lambda cidr: self._do_move_comp_to_subnet(comp_name, cidr))

    def _do_move_comp_to_subnet(self, comp_name: str, new_cidr: str):
        for forest in self.config.forests:
            for domain in forest.domains:
                for comp in domain.computers:
                    if comp.name == comp_name:
                        new_subnet_id = StandConfig.make_subnet_id(new_cidr)

                        def execute(comp=comp):
                            comp.subnet_id = new_subnet_id

                        def undo(comp=comp):
                            comp.subnet_id = ""

                        action = HistoryAction(
                            description=f"Переместить {comp_name} в подсеть {new_cidr}",
                            execute_fn=execute,
                            undo_fn=undo,
                        )
                        self._execute_and_refresh(action)
                        return

    # --- Import/Export ---

    def _import_yaml(self):
        path = filedialog.askopenfilename(
            title="Импорт из YAML",
            filetypes=[("YAML files", "*.yaml *.yml"), ("All files", "*.*")],
        )
        if path:
            try:
                new_config = load_from_file(path)
                old_config = self.config

                def execute():
                    self.config = new_config

                def undo():
                    self.config = old_config

                action = HistoryAction(
                    description=f"Импорт из {path}",
                    execute_fn=execute,
                    undo_fn=undo,
                )
                self._execute_and_refresh(action)
            except StorageError as e:
                messagebox.showerror("Ошибка импорта", str(e))

    def _export_yaml(self):
        path = filedialog.asksaveasfilename(
            title="Экспорт в YAML",
            defaultextension=".yaml",
            filetypes=[("YAML files", "*.yaml"), ("All files", "*.*")],
        )
        if path:
            try:
                save_to_file(self.config, path)
                self._set_status(f"Экспортировано в {path}")
            except Exception as e:
                messagebox.showerror("Ошибка экспорта", str(e))

    # --- Helpers ---

    def _get_all_dc_names(self) -> list[str]:
        names = []
        for forest in self.config.forests:
            for domain in forest.domains:
                names.extend(dc.name for dc in domain.domain_controllers)
        return names

    def run(self):
        self.root.mainloop()
