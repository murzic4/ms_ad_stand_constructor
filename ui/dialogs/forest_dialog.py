from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig, Subnet
from models.enums import FunctionalLevel, WINDOWS_SERVER_DC_OS, LINUX_DC_OS
from .subnet_dialog import SubnetDialog
import ipaddress


class ForestDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig, callback=None):
        super().__init__(parent)
        self.title("Создать лес")
        self.geometry("500x650")
        self.resizable(False, False)
        self.config = config
        self.callback = callback
        self.result = None

        self.transient(parent)
        self.grab_set()

        self._create_widgets()

    def _suggest_next_ip(self, subnet_cidr: str) -> str:
        try:
            network = ipaddress.ip_network(subnet_cidr, strict=False)
        except ValueError:
            return ""
        used_ips = set()
        for addr in self.config.addresses.values():
            try:
                used_ips.add(ipaddress.ip_address(addr.ip.split("/")[0]))
            except ValueError:
                pass
        for host in range(10, 255):
            candidate = network.network_address + host
            if candidate not in used_ips:
                return f"{candidate}/{network.prefixlen}"
        return ""

    def _create_widgets(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Step 1: Forest
        step1 = ttk.Frame(notebook)
        notebook.add(step1, text="Шаг 1: Лес")
        self._create_forest_step(step1)

        # Step 2: Primary DC
        step2 = ttk.Frame(notebook)
        notebook.add(step2, text="Шаг 2: Первый DC")
        self._create_dc_step(step2)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        self._prev_btn = ttk.Button(btn_frame, text="Назад",
                                   command=lambda: notebook.select(0))
        self._prev_btn.pack(side=tk.LEFT)

        self._next_btn = ttk.Button(btn_frame, text="Далее",
                                   command=lambda: notebook.select(1))
        self._next_btn.pack(side=tk.RIGHT)

        self._create_btn = ttk.Button(btn_frame, text="Создать",
                                     command=self._on_create)
        self._create_btn.pack(side=tk.RIGHT, padx=5)

        self._cancel_btn = ttk.Button(btn_frame, text="Отмена",
                                     command=self.destroy)
        self._cancel_btn.pack(side=tk.LEFT)

        self._notebook = notebook

        # Track tab changes to enable/disable buttons
        def _on_tab_changed(event):
            idx = notebook.index(notebook.select())
            self._prev_btn.config(state="disabled" if idx == 0 else "normal")
            self._next_btn.config(state="disabled" if idx == 1 else "normal")

        notebook.bind("<<NotebookTabChanged>>", _on_tab_changed)
        self._prev_btn.config(state="disabled")

    def _create_forest_step(self, parent: ttk.Frame):
        ttk.Label(parent, text="Имя корневого домена (FQDN):").pack(anchor=tk.W, pady=(10, 0))
        self._domain_name = ttk.Entry(parent, width=40)
        self._domain_name.pack(fill=tk.X, pady=5)
        self._domain_name.insert(0, "ad.contoso.com")

        ttk.Label(parent, text="Функциональный режим леса:").pack(anchor=tk.W, pady=(10, 0))
        self._fl_var = tk.StringVar(value="Windows Server 2019")
        fl_combo = ttk.Combobox(parent, textvariable=self._fl_var,
                               values=[fl.value for fl in FunctionalLevel],
                               state="readonly", width=37)
        fl_combo.pack(fill=tk.X, pady=5)
        fl_combo.bind("<<ComboboxSelected>>", self._on_fl_changed)

        ttk.Label(parent, text="ОС первого DC будет ограничена\nвыбранным режимом леса.",
                 foreground="gray").pack(anchor=tk.W, pady=5)

    def _create_dc_step(self, parent: ttk.Frame):
        ttk.Label(parent, text="Имя контроллера:").pack(anchor=tk.W, pady=(10, 0))
        self._dc_name_entry = ttk.Entry(parent, width=40)
        self._dc_name_entry.pack(fill=tk.X, pady=5)
        self._dc_name_entry.insert(0, "DC1")

        ttk.Label(parent, text="Операционная система:").pack(anchor=tk.W, pady=(10, 0))
        self._os_var = tk.StringVar(value="Windows Server 2022 Core")
        self._os_combo = ttk.Combobox(parent, textvariable=self._os_var,
                                     values=WINDOWS_SERVER_DC_OS + LINUX_DC_OS,
                                     state="readonly", width=37)
        self._os_combo.pack(fill=tk.X, pady=5)

        # Subnet FIRST (above IP) with "Create" button
        subnet_frame = ttk.Frame(parent)
        subnet_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(subnet_frame, text="Подсеть (CIDR):").pack(side=tk.LEFT)
        ttk.Button(subnet_frame, text="+", width=3,
                  command=self._create_subnet).pack(side=tk.RIGHT)

        subnet_values = [s.cidr for s in self.config.subnets]
        first_subnet = subnet_values[0] if subnet_values else ""
        self._subnet_var = tk.StringVar(value=first_subnet)
        self._subnet_combo = ttk.Combobox(parent, textvariable=self._subnet_var,
                                         values=subnet_values, width=37)
        self._subnet_combo.pack(fill=tk.X, pady=5)
        self._subnet_combo.bind("<<ComboboxSelected>>", self._on_subnet_changed)

        # IP SECOND (depends on subnet)
        ttk.Label(parent, text="IP-адрес (с маской):").pack(anchor=tk.W, pady=(10, 0))
        default_ip = self._suggest_next_ip(first_subnet) if first_subnet else ""
        self._ip_var = tk.StringVar(value=default_ip)
        existing_ips = [addr.ip for addr in self.config.addresses.values()]
        ttk.Combobox(parent, textvariable=self._ip_var,
                    values=existing_ips, width=37).pack(fill=tk.X, pady=5)

        ttk.Label(parent, text="Сайт:").pack(anchor=tk.W, pady=(10, 0))
        self._site_var = tk.StringVar(value="Default-First-Site-Name")
        self._site_entry = ttk.Entry(parent, textvariable=self._site_var, width=40)
        self._site_entry.pack(fill=tk.X, pady=5)

        self._dns_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="DNS-сервер на этом DC",
                       variable=self._dns_var).pack(anchor=tk.W, pady=5)


    def _create_subnet(self):
        def on_subnet_created(data):
            subnet = Subnet(cidr=data["cidr"], id=data["id"],
                           site=data.get("site", ""), gateway=data.get("gateway", ""))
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
            suggested = self._suggest_next_ip(subnet_cidr)
            if suggested:
                self._ip_var.set(suggested)

    def _on_fl_changed(self, event=None):
        fl = self._fl_var.get()
        if fl == "Samba":
            self._os_combo.config(values=LINUX_DC_OS)
            self._os_var.set(LINUX_DC_OS[0])
        else:
            self._os_combo.config(values=WINDOWS_SERVER_DC_OS + LINUX_DC_OS)
            self._os_var.set("Windows Server 2022 Core")

    def _on_create(self):
        domain_name = self._domain_name.get().strip()
        if not domain_name:
            messagebox.showerror("Ошибка", "Введите имя корневого домена")
            return

        existing_forest_names = [f.name for f in self.config.forests]
        if domain_name in existing_forest_names:
            messagebox.showerror("Ошибка", f"Лес с именем '{domain_name}' уже существует")
            return

        ip_str = self._ip_var.get().strip()
        if not ip_str:
            messagebox.showerror("Ошибка", "Введите IP-адрес")
            return

        try:
            if "/" in ip_str:
                ip_addr = ipaddress.ip_interface(ip_str)
                ip_base = str(ip_addr.ip)
                prefix = ip_addr.network.prefixlen
            else:
                ip_addr = ipaddress.ip_address(ip_str)
                ip_base = str(ip_addr)
                prefix = 24
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный IP-адрес")
            return

        subnet_cidr = self._subnet_var.get().strip()
        if not subnet_cidr:
            subnet_cidr = f"{ip_base.rsplit('.', 1)[0]}.0/{prefix}"

        dc_name = self._dc_name_entry.get().strip() or "DC1"

        self.result = {
            "domain_name": domain_name,
            "functional_level": self._fl_var.get(),
            "dc_name": dc_name,
            "os": self._os_var.get(),
            "ip": ip_str,
            "subnet_cidr": subnet_cidr,
            "site": self._site_var.get().strip() or "Default-First-Site-Name",
            "dns_server": self._dns_var.get(),
        }

        if self.callback:
            self.callback(self.result)
        self.destroy()
