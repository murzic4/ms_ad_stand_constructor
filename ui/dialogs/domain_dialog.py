from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig, Subnet
from models.enums import WINDOWS_SERVER_DC_OS, LINUX_DC_OS
from .subnet_dialog import SubnetDialog
import ipaddress


class DomainDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig,
                 forest_name: str = "", domain_type: str = "",
                 parent_domain: str = "", callback=None):
        super().__init__(parent)
        self.title("Добавить дочерний домен")
        self.geometry("500x720")
        self.resizable(False, False)
        self.config = config
        self.forest_name = forest_name
        self.domain_type = domain_type
        self.parent_domain = parent_domain
        self.callback = callback
        self.result = None
        self._dialog_subnets: list[Subnet] = []

        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Forest selection
        ttk.Label(frame, text="Лес:").pack(anchor=tk.W, pady=(0, 5))
        forest_names = [f.name for f in self.config.forests]
        self._forest_var = tk.StringVar(value=self.forest_name or (forest_names[0] if forest_names else ""))
        ttk.Combobox(frame, textvariable=self._forest_var,
                    values=forest_names, state="readonly",
                    width=40).pack(fill=tk.X, pady=(0, 10))

        # Parent domain
        ttk.Label(frame, text="Родительский домен:").pack(anchor=tk.W, pady=(0, 5))
        self._parent_var = tk.StringVar()
        self._parent_combo = ttk.Combobox(frame, textvariable=self._parent_var,
                                         values=[], state="readonly", width=40)
        self._parent_combo.pack(fill=tk.X, pady=(0, 10))
        self._forest_var.trace_add("write", self._update_parent_domains)

        # Domain type
        ttk.Label(frame, text="Тип домена:").pack(anchor=tk.W, pady=(0, 5))
        default_type = "TreeRoot" if self.domain_type == "tree-root" else "Child"
        self._domain_type_var = tk.StringVar(value=default_type)
        ttk.Combobox(frame, textvariable=self._domain_type_var,
                    values=["Child", "TreeRoot"], state="readonly",
                    width=40).pack(fill=tk.X, pady=(0, 10))
        self._domain_type_var.trace_add("write", self._on_type_changed)

        # Child domain name
        ttk.Label(frame, text="Имя дочернего домена (NetBIOS):").pack(anchor=tk.W, pady=(0, 5))
        self._child_name = ttk.Entry(frame, width=40)
        self._child_name.pack(fill=tk.X, pady=(0, 10))
        self._child_name.insert(0, "child")

        self._dns_hint = ttk.Label(frame, text="(полное имя будет: child.parent.domain)",
                                      foreground="gray")
        self._dns_hint.pack(anchor=tk.W, pady=(0, 10))

        # DC Name
        ttk.Label(frame, text="Имя первого DC:").pack(anchor=tk.W, pady=(0, 5))
        self._dc_name_entry = ttk.Entry(frame, width=40)
        self._dc_name_entry.pack(fill=tk.X, pady=(0, 10))
        existing_dc_names = []
        for f in self.config.forests:
            for d in f.domains:
                existing_dc_names.extend(dc.name for dc in d.domain_controllers)
        suggested = self.config.auto_name("DC", existing_dc_names)
        self._dc_name_entry.insert(0, suggested)

        # OS
        ttk.Label(frame, text="ОС первого DC:").pack(anchor=tk.W, pady=(0, 5))
        self._os_var = tk.StringVar(value="Windows Server 2022 Core")
        ttk.Combobox(frame, textvariable=self._os_var,
                    values=WINDOWS_SERVER_DC_OS + LINUX_DC_OS, state="readonly",
                    width=40).pack(fill=tk.X, pady=(0, 10))

        # Subnet FIRST (above IP) with "Create" button
        subnet_frame = ttk.Frame(frame)
        subnet_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(subnet_frame, text="Подсеть (CIDR):").pack(side=tk.LEFT)
        ttk.Button(subnet_frame, text="+", width=3,
                  command=self._create_subnet).pack(side=tk.RIGHT)

        subnet_values = [s.cidr for s in self.config.subnets]
        first_subnet = subnet_values[0] if subnet_values else ""
        self._subnet_var = tk.StringVar(value=first_subnet)
        self._subnet_combo = ttk.Combobox(frame, textvariable=self._subnet_var,
                                         values=subnet_values, width=40)
        self._subnet_combo.pack(fill=tk.X, pady=(0, 10))
        self._subnet_combo.bind("<<ComboboxSelected>>", self._on_subnet_changed)

        # IP SECOND (depends on subnet)
        ttk.Label(frame, text="IP-адрес (с маской):").pack(anchor=tk.W, pady=(0, 5))
        default_ip = self.config.suggest_next_ip(first_subnet) if first_subnet else ""
        self._ip_var = tk.StringVar(value=default_ip)
        existing_ips = [addr.ip for addr in self.config.addresses.values()]
        ttk.Combobox(frame, textvariable=self._ip_var,
                    values=existing_ips, width=40).pack(fill=tk.X, pady=(0, 10))

        # Site
        ttk.Label(frame, text="Сайт:").pack(anchor=tk.W, pady=(0, 5))
        self._site_var = tk.StringVar(value="Default-First-Site-Name")
        self._site_combo = ttk.Combobox(frame, textvariable=self._site_var,
                                        values=[], width=40)
        self._site_combo.pack(fill=tk.X, pady=(0, 10))

        # DNS
        self._dns_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="DNS-сервер на этом DC",
                       variable=self._dns_var).pack(anchor=tk.W, pady=(0, 5))

        # DNS IP
        ttk.Label(frame, text="DNS IP адрес:").pack(anchor=tk.W, pady=(0, 5))
        dns_ips = self.config.get_dns_ips()
        self._dns_ip_var = tk.StringVar(value=default_ip.split("/")[0] if default_ip else "")
        self._dns_ip_combo = ttk.Combobox(frame, textvariable=self._dns_ip_var,
                                         values=dns_ips, state="readonly", width=40)
        self._dns_ip_combo.pack(fill=tk.X, pady=(0, 10))
        self._dns_var.trace_add("write", self._on_dns_toggle)
        self._ip_var.trace_add("write", self._on_ip_changed)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Создать",
                  command=self._on_create).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена",
                  command=self.destroy).pack(side=tk.RIGHT, padx=5)

        # Initialize parent domains and sites after all widgets are created
        self._update_parent_domains()

    def _on_type_changed(self, *args):
        if self._domain_type_var.get() == "TreeRoot":
            self._dns_hint.config(text="(DNS-имя: введённое имя — без родительского домена)")
        else:
            self._dns_hint.config(text="(полное имя будет: child.parent.domain)")

    def _create_subnet(self):
        def on_subnet_created(data):
            subnet = Subnet(cidr=data["cidr"], id=data["id"],
                           site=data.get("site", ""), gateway=data.get("gateway", ""))
            self._dialog_subnets.append(subnet)
            self.config.subnets.append(subnet)
            current_values = list(self._subnet_combo["values"])
            if subnet.cidr not in current_values:
                current_values.append(subnet.cidr)
                self._subnet_combo.config(values=current_values)
            self._subnet_var.set(subnet.cidr)
            self._on_subnet_changed()
        SubnetDialog(self, self.config, callback=on_subnet_created)

    def _on_subnet_changed(self, event=None):
        subnet_cidr = self._subnet_var.get().strip()
        if subnet_cidr:
            suggested = self.config.suggest_next_ip(subnet_cidr)
            if suggested:
                self._ip_var.set(suggested)

    def _on_dns_toggle(self, *args):
        if self._dns_var.get():
            ip = self._ip_var.get().split("/")[0]
            self._dns_ip_combo.config(values=[ip])
            self._dns_ip_var.set(ip)
        else:
            dns_ips = self.config.get_dns_ips()
            self._dns_ip_combo.config(values=dns_ips)
            if dns_ips:
                self._dns_ip_var.set(dns_ips[0])

    def _on_ip_changed(self, *args):
        if self._dns_var.get():
            self._dns_ip_var.set(self._ip_var.get().split("/")[0])

    def _update_parent_domains(self, *args):
        forest_name = self._forest_var.get()
        forest = self.config.find_forest(forest_name)
        if forest:
            domain_names = [d.name for d in forest.domains]
            self._parent_combo.config(values=domain_names)
            if self.parent_domain and self.parent_domain in domain_names:
                self._parent_var.set(self.parent_domain)
            elif domain_names:
                self._parent_var.set(domain_names[0])

            # Update site dropdown with this forest's sites
            sites = ["Default-First-Site-Name"]
            for s in forest.sites:
                if s not in sites:
                    sites.append(s)
            self._site_combo.config(values=sites)
            if self._site_var.get() not in sites:
                self._site_var.set(sites[0])

    def _on_create(self):
        parent_domain = self._parent_var.get()
        child_name = self._child_name.get().strip()
        if not child_name:
            messagebox.showerror("Ошибка", "Введите имя дочернего домена")
            return

        ip_str = self._ip_var.get().strip()
        if not ip_str:
            messagebox.showerror("Ошибка", "Введите IP-адрес")
            return

        try:
            if "/" in ip_str:
                ip_addr = ipaddress.ip_interface(ip_str)
            else:
                ipaddress.ip_address(ip_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный IP-адрес")
            return

        if not self.config.is_ip_available(ip_str):
            messagebox.showerror("Ошибка", f"IP-адрес '{ip_str}' уже используется")
            return

        if self._domain_type_var.get() == "TreeRoot":
            # TreeRoot: only the child name, no parent DNS
            full_name = child_name
        else:
            full_name = f"{child_name}.{parent_domain}"

        # Check DNS name uniqueness within this forest
        forest = self.config.find_forest(self._forest_var.get())
        if forest and forest.has_domain(full_name):
            messagebox.showerror("Ошибка", f"Домен с DNS-именем '{full_name}' уже существует в лесу '{forest.name}'")
            return

        dc_name = self._dc_name_entry.get().strip() or "DC1"

        self.result = {
            "forest_name": self._forest_var.get(),
            "parent_domain": parent_domain,
            "domain_name": full_name,
            "child_name": child_name,
            "domain_type": "tree-root" if self._domain_type_var.get() == "TreeRoot" else "child",
            "dc_name": dc_name,
            "os": self._os_var.get(),
            "ip": ip_str,
            "subnet_cidr": self._subnet_var.get().strip(),
            "site": self._site_var.get().strip() or "Default-First-Site-Name",
            "dns_server": self._dns_var.get(),
            "dns": self._dns_ip_var.get(),
        }

        if self.callback:
            self.callback(self.result)
        self.destroy()

    def destroy(self):
        if self.result is None:
            for s in self._dialog_subnets:
                self.config.subnets = [x for x in self.config.subnets if x is not s]
        super().destroy()
