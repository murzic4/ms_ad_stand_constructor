import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig


class SubnetDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig, callback=None):
        super().__init__(parent)
        self.title("Создать подсеть")
        self.geometry("350x250")
        self.resizable(False, False)
        self.config = config
        self.callback = callback
        self.result = None

        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # CIDR
        ttk.Label(frame, text="CIDR (например, 192.168.1.0/24):").pack(anchor=tk.W, pady=(0, 5))
        self._cidr_entry = ttk.Entry(frame, width=30)
        self._cidr_entry.pack(fill=tk.X, pady=(0, 10))
        self._cidr_entry.insert(0, "10.1.188.0/22")

        # Site
        ttk.Label(frame, text="Сайт (опционально):").pack(anchor=tk.W, pady=(0, 5))
        all_sites = self.config.get_all_site_names()
        self._site_var = tk.StringVar()
        ttk.Combobox(frame, textvariable=self._site_var,
                    values=[""] + all_sites, width=30).pack(fill=tk.X, pady=(0, 10))

        # Gateway
        ttk.Label(frame, text="Шлюз (опционально):").pack(anchor=tk.W, pady=(0, 5))
        self._gateway_entry = ttk.Entry(frame, width=30)
        self._gateway_entry.pack(fill=tk.X, pady=(0, 10))

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Создать",
                  command=self._on_create).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена",
                  command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def _on_create(self):
        cidr = self._cidr_entry.get().strip()
        if not cidr:
            messagebox.showerror("Ошибка", "Введите CIDR подсети")
            return

        # Validate CIDR format
        import ipaddress
        try:
            ipaddress.ip_network(cidr, strict=False)
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный CIDR формат")
            return

        # Generate ID
        subnet_id = f"subnet-{cidr.replace('.', '-').replace('/', '-')}"

        self.result = {
            "cidr": cidr,
            "id": subnet_id,
            "site": self._site_var.get().strip(),
            "gateway": self._gateway_entry.get().strip(),
        }

        if self.callback:
            self.callback(self.result)
        self.destroy()
