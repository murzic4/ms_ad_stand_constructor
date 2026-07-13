from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig, Subnet
from models.enums import WINDOWS_SERVER_DC_OS, LINUX_DC_OS
from .subnet_dialog import SubnetDialog
import ipaddress


class DcDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig,
                 domain_name: str = "", callback=None):
        super().__init__(parent)
        self.title("Добавить контроллер домена")
        self.geometry("450x520")
        self.resizable(False, False)
        self.config = config
        self.domain_name = domain_name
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

        # Domain selection
        ttk.Label(frame, text="Домен:").pack(anchor=tk.W, pady=(0, 5))
        domain_names = self.config.get_all_domain_names()
        self._domain_var = tk.StringVar(value=self.domain_name or (domain_names[0] if domain_names else ""))
        ttk.Combobox(frame, textvariable=self._domain_var,
                    values=domain_names, state="readonly",
                    width=38).pack(fill=tk.X, pady=(0, 10))

        # DC Name
        ttk.Label(frame, text="Имя контроллера:").pack(anchor=tk.W, pady=(0, 5))
        self._dc_name_entry = ttk.Entry(frame, width=38)
        self._dc_name_entry.pack(fill=tk.X, pady=(0, 10))
        existing_dc_names = []
        for forest in self.config.forests:
            for domain in forest.domains:
                existing_dc_names.extend(dc.name for dc in domain.domain_controllers)
        suggested = self.config.auto_name("DC", existing_dc_names)
        self._dc_name_entry.insert(0, suggested)

        # OS
        ttk.Label(frame, text="Операционная система:").pack(anchor=tk.W, pady=(0, 5))
        self._os_var = tk.StringVar(value="Windows Server 2022 Core")
        ttk.Combobox(frame, textvariable=self._os_var,
                    values=WINDOWS_SERVER_DC_OS + LINUX_DC_OS, state="readonly",
                    width=38).pack(fill=tk.X, pady=(0, 10))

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
                                         values=subnet_values, width=38)
        self._subnet_combo.pack(fill=tk.X, pady=(0, 10))
        self._subnet_combo.bind("<<ComboboxSelected>>", self._on_subnet_changed)

        # IP SECOND (depends on subnet)
        ttk.Label(frame, text="IP-адрес (с маской):").pack(anchor=tk.W, pady=(0, 5))
        default_ip = self.config.suggest_next_ip(first_subnet) if first_subnet else ""
        self._ip_var = tk.StringVar(value=default_ip)
        existing_ips = [addr.ip for addr in self.config.addresses.values()]
        ttk.Combobox(frame, textvariable=self._ip_var,
                    values=existing_ips, width=38).pack(fill=tk.X, pady=(0, 10))

        # Site
        ttk.Label(frame, text="Сайт:").pack(anchor=tk.W, pady=(0, 5))
        sites = self._get_sites_for_selected_domain()
        self._site_var = tk.StringVar(value=sites[0] if sites else "")
        self._site_combo = ttk.Combobox(frame, textvariable=self._site_var,
                                        values=sites, width=38)
        self._site_combo.pack(fill=tk.X, pady=(0, 10))
        self._domain_var.trace_add("write", self._on_domain_changed)

        # DNS
        self._dns_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="DNS-сервер на этом DC",
                       variable=self._dns_var).pack(anchor=tk.W, pady=(0, 5))

        # DNS IP
        ttk.Label(frame, text="DNS IP адрес:").pack(anchor=tk.W, pady=(0, 5))
        dns_ips = self.config.get_dns_ips()
        self._dns_ip_var = tk.StringVar(value=default_ip.split("/")[0] if default_ip else "")
        self._dns_ip_combo = ttk.Combobox(frame, textvariable=self._dns_ip_var,
                                         values=dns_ips, state="readonly", width=38)
        self._dns_ip_combo.pack(fill=tk.X, pady=(0, 10))
        self._dns_var.trace_add("write", self._on_dns_toggle)
        self._ip_var.trace_add("write", self._on_ip_changed)

        # GC
        self._gc_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Глобальный каталог (GC)",
                       variable=self._gc_var).pack(anchor=tk.W, pady=(0, 5))


        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Добавить",
                  command=self._on_create).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена",
                  command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def _create_subnet(self):
        def on_subnet_created(data):
            subnet = Subnet(cidr=data["cidr"], id=data["id"],
                           site=data.get("site", ""), gateway=data.get("gateway", ""))
            self._dialog_subnets.append(subnet)
            self.config.subnets.append(subnet)
            # Update combobox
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

    def _get_sites_for_selected_domain(self) -> list[str]:
        domain_qualified = self._domain_var.get()
        if not domain_qualified:
            return []
        forest_name = domain_qualified.split("(", 1)[-1].rstrip(")")
        forest = self.config.find_forest(forest_name)
        if not forest:
            return []
        sites = ["Default-First-Site-Name"]
        for s in forest.sites:
            if s not in sites:
                sites.append(s)
        return sites

    def _on_domain_changed(self, *args):
        sites = self._get_sites_for_selected_domain()
        self._site_combo.config(values=sites)
        if self._site_var.get() not in sites:
            self._site_var.set(sites[0] if sites else "")

    def _on_create(self):
        domain_name = self._domain_var.get()
        dc_name = self._dc_name_entry.get().strip()
        if not dc_name:
            messagebox.showerror("Ошибка", "Введите имя контроллера")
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

        self.result = {
            "domain_name": domain_name,
            "name": dc_name,
            "os": self._os_var.get(),
            "ip": ip_str,
            "subnet_cidr": self._subnet_var.get().strip(),
            "site": self._site_var.get().strip(),
            "dns_server": self._dns_var.get(),
            "dns": self._dns_ip_var.get(),
            "global_catalog": self._gc_var.get(),
        }

        if self.callback:
            self.callback(self.result)
        self.destroy()

    def destroy(self):
        if self.result is None:
            for s in self._dialog_subnets:
                self.config.subnets = [x for x in self.config.subnets if x is not s]
        super().destroy()
