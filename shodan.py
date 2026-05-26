import asyncio
import re
import json
import secrets
import queue
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import aiohttp
import dns.asyncresolver

# High-Yield Technical Subdomain Wordlist (250+ Enterprise Target Vectors)
EXTENDED_WORDLIST = [
    "www", "mail", "remote", "blog", "webmail", "server", "ns1", "ns2", "smtp", "vpn", "secure", "dev", "staging", "api", 
    "test", "portal", "admin", "cloud", "autodiscover", "app", "git", "gitlab", "cpanel", "whm", "shop", "status", "ftp", 
    "crm", "assets", "static", "vps", "monitor", "apps", "api-dev", "beta", "demo", "prod", "internal", "devops", "jenkins",
    "docker", "kubernetes", "aws", "gcp", "azure", "sonar", "grafana", "elastic", "kibana", "db", "database", "sql", "mariadb",
    "postgres", "redis", "cache", "auth", "login", "sso", "identity", "oauth", "api-v1", "api-v2", "sandbox", "uat", "staging-api",
    "dev-api", "management", "console", "dashboard", "panel", "root", "support", "help", "billing", "invoice", "payment", "store",
    "checkout", "media", "images", "cdn", "static-assets", "download", "upload", "file", "files", "storage", "backup", "archive",
    "node", "cluster", "lb", "loadbalancer", "proxy", "gateway", "router", "fw", "firewall", "ids", "ips", "vpn-gate", "connect",
    "office", "staff", "employee", "hr", "payroll", "wiki", "docs", "kb", "training", "intranet", "local", "private", "corp"
]

class ModernRoundedButton(tk.Canvas):
    """Custom canvas-drawn button with geometric rounded corners, border mapping, and hover transitions."""
    def __init__(self, parent, text, command, bg_color, hover_color, text_color, border_color=None, width=220, height=36, radius=10, state="normal"):
        super().__init__(parent, width=width, height=height, bg="#222831", bd=0, highlightthickness=0, cursor="hand2")
        self.text = text
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.radius = radius
        self.width = width
        self.height = height
        self._button_state = state

        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.draw_element(self.bg_color)

    def draw_element(self, fill_color):
        self.delete("all")
        t_color = "#393E46" if self._button_state == "disabled" else self.text_color
        f_color = "#222831" if self._button_state == "disabled" else fill_color
        
        r, w, h = self.radius, self.width, self.height
        points = [r, 0, w-r, 0, w, 0, w, r, w, h-r, w, h, w-r, h, r, h, 0, h, 0, h-r, 0, r, 0, 0]
        self.create_polygon(points, smooth=True, fill=f_color, tags="bg")
        
        if self.border_color and self._button_state != "disabled":
            self.create_polygon(points, smooth=True, fill="", outline=self.border_color, width=1)
            
        self.create_text(w/2, h/2, text=self.text, fill=t_color, font=("Segoe UI", 10, "bold"), tags="text")

    def configure_state(self, state):
        self._button_state = state
        self.configure(cursor="arrow" if state == "disabled" else "hand2")
        self.draw_element(self.bg_color)

    def _on_press(self, event):
        if self._button_state != "disabled" and self.command: self.command()

    def _on_enter(self, event):
        if self._button_state != "disabled": self.draw_element(self.hover_color)

    def _on_leave(self, event):
        if self._button_state != "disabled": self.draw_element(self.bg_color)


class CyberScanPlatform:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXUS // ASSET RECON DISCOVERY ENGINE")
        self.root.geometry("1450x850")
        self.root.minsize(1200, 750)
        
        # --- ColorHunt Palette Assignment (222831 | 393E46 | 00ADB5 | EEEEEE) ---
        self.c_dark = "#222831"       
        self.c_surface = "#393E46"    
        self.c_cyan = "#00ADB5"       
        self.c_light = "#EEEEEE"      
        self.c_muted = "#717984"      

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.apply_theme_specifications()
        self.root.configure(bg=self.c_dark)
        
        # Thread-Safe Communication Queue Elements
        self.ui_queue = queue.Queue()
        
        # Operational Tracker State Matrix Maps
        self.master_inventory = {}
        self.wildcard_ips = set()
        self.is_running = False
        self.async_loop = None

        self.assemble_ui()
        self.start_queue_listener_loop()

    def apply_theme_specifications(self):
        self.style.configure(".", background=self.c_dark, foreground=self.c_light, font=("Segoe UI", 10))
        self.style.configure("TFrame", background=self.c_dark)
        self.style.configure("Surface.TFrame", background=self.c_surface, relief="flat", borderwidth=0)
        
        self.style.configure("TLabel", background=self.c_dark, foreground=self.c_light)
        self.style.configure("Surface.TLabel", background=self.c_surface, foreground=self.c_light)
        self.style.configure("Headline.TLabel", background=self.c_surface, foreground=self.c_cyan, font=("Segoe UI", 11, "bold"))
        self.style.configure("Metric.TLabel", background=self.c_surface, foreground=self.c_light, font=("Segoe UI", 18, "bold"))
        
        self.style.configure("TEntry", fieldbackground=self.c_dark, foreground=self.c_light, bordercolor=self.c_surface, insertcolor=self.c_light)
        
        # CRITICAL RE-STYLE: Explicit configuration to override native dark theme text dropouts
        self.style.configure("Treeview", 
                             background=self.c_surface, 
                             fieldbackground=self.c_surface, 
                             foreground=self.c_light, 
                             rowheight=32, 
                             borderwidth=0, 
                             font=("Segoe UI", 10))
        
        self.style.configure("Treeview.Heading", background=self.c_dark, foreground=self.c_cyan, relief="flat", font=("Segoe UI", 10, "bold"))
        self.style.map("Treeview", background=[("selected", self.c_cyan)], foreground=[("selected", self.c_dark)])

        # Progress bar design layouts mapping properties
        self.style.configure("Cyber.Horizontal.TProgressbar", thickness=10, borderwidth=0, troughcolor=self.c_dark, background=self.c_cyan, relief="flat")

    def assemble_ui(self):
        sidebar = ttk.Frame(self.root, style="Surface.TFrame", padding=20)
        sidebar.pack(side="left", fill="y", padx=15, pady=15)
        
        ttk.Label(sidebar, text="⚡ NEXUS RECON", font=("Segoe UI", 14, "bold"), foreground=self.c_cyan, background=self.c_surface).pack(anchor="w", pady=(0, 25))
        
        ttk.Label(sidebar, text="ROOT TARGET SCOPE:", background=self.c_surface, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.target_input = ttk.Entry(sidebar, width=28, font=("Segoe UI", 11))
        self.target_input.insert(0, "google.com")
        self.target_input.pack(fill="x", pady=(5, 25))
        
        self.btn_run = ModernRoundedButton(sidebar, "LAUNCH CORE HARVEST", self.fire_hunting_sequence, self.c_cyan, "#00c2cc", self.c_dark, width=220)
        self.btn_run.pack(pady=8)
        
        self.btn_halt = ModernRoundedButton(sidebar, "HALT RUNTIME THREADS", self.kill_active_processes, "#d9534f", "#c9302c", self.c_light, width=220, state="disabled")
        self.btn_halt.pack(pady=8)
        self.btn_halt.configure_state("disabled")
        
        telemetry_frame = ttk.Frame(sidebar, style="Surface.TFrame", padding=12)
        telemetry_frame.pack(fill="x", side="bottom", pady=5)
        
        ttk.Label(telemetry_frame, text="ENGINE STATUS", style="Headline.TLabel").pack(anchor="w", pady=(0,8))
        ttk.Label(telemetry_frame, text="DISCOVERED HOSTS:", background=self.c_surface, font=("Segoe UI", 8, "bold"), foreground=self.c_muted).pack(anchor="w")
        self.lbl_discovered = ttk.Label(telemetry_frame, text="0", style="Metric.TLabel")
        self.lbl_discovered.pack(anchor="w", pady=(0,8))
        ttk.Label(telemetry_frame, text="UNIQUE TARGET NET-IPs:", background=self.c_surface, font=("Segoe UI", 8, "bold"), foreground=self.c_muted).pack(anchor="w")
        self.lbl_active = ttk.Label(telemetry_frame, text="0", style="Metric.TLabel")
        self.lbl_active.pack(anchor="w")

        # Layout allocation overhaul: Switched to responsive flex scaling rules components
        main_display = ttk.Frame(self.root, padding=(0, 15, 15, 15))
        main_display.pack(side="right", fill="both", expand=True)
        
        banner = ttk.Frame(main_display, style="Surface.TFrame", padding=14)
        banner.pack(fill="x", pady=(0, 15))
        self.lbl_status = ttk.Label(banner, text="SYSTEM STATUS :: ENGINE DISENGAGED // IDLE LISTENER", font=("Segoe UI", 10, "bold"), foreground=self.c_cyan, background=self.c_surface)
        self.lbl_status.pack(side="left")
        
        table_box = ttk.Frame(main_display)
        table_box.pack(fill="both", expand=True)
        
        cols = ("domain", "ips", "status")
        self.datagrid = ttk.Treeview(table_box, columns=cols, show="headings", selectmode="extended")
        
        self.datagrid.heading("domain", text="IDENTIFIED TARGET ASSET")
        self.datagrid.heading("ips", text="RESOLVED IP DISCOVERY CHANNELS")
        self.datagrid.heading("status", text="DNS ROUTING STATUS")
        
        # Expanded width boundaries to ensure loaded string metrics align correctly without text wrapping
        self.datagrid.column("domain", width=380, anchor="w")
        self.datagrid.column("ips", width=420, anchor="w")
        self.datagrid.column("status", width=220, anchor="center")
        
        self.datagrid.bind("<Double-1>", self.execute_inline_row_copy)
        self.datagrid.bind("<Control-c>", self.execute_keyboard_row_copy)
        
        vsb = ttk.Scrollbar(table_box, orient="vertical", command=self.datagrid.yview)
        hsb = ttk.Scrollbar(table_box, orient="horizontal", command=self.datagrid.xview)
        self.datagrid.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.datagrid.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        table_box.grid_columnconfigure(0, weight=1)
        table_box.grid_rowconfigure(0, weight=1)
        
        self.progress_bar = ttk.Progressbar(main_display, orient="horizontal", mode="determinate", style="Cyber.Horizontal.TProgressbar")
        self.progress_bar.pack(fill="x", pady=(15, 0))
        
        footer = ttk.Frame(main_display, padding=(0, 15, 0, 0))
        footer.pack(fill="x")
        
        self.btn_exp_sub = ModernRoundedButton(footer, "TXT: SUBDOMAINS", self.export_subdomains_txt, self.c_surface, "#454b54", self.c_light, border_color=self.c_surface, width=180, height=34, radius=8)
        self.btn_exp_sub.pack(side="left", padx=4)
        
        self.btn_exp_ips = ModernRoundedButton(footer, "TXT: RESOLVED IPs", self.export_ips_txt, self.c_surface, "#454b54", self.c_light, border_color=self.c_surface, width=180, height=34, radius=8)
        self.btn_exp_ips.pack(side="left", padx=4)

        self.btn_copy_ext = ModernRoundedButton(footer, "CLIPBOARD EXTENSION SYNC", self.copy_urls_to_clipboard, self.c_surface, "#454b54", self.c_light, border_color=self.c_surface, width=220, height=34, radius=8)
        self.btn_copy_ext.pack(side="left", padx=4)

        self.btn_exp_all = ModernRoundedButton(footer, "EXPORT JSON RECON MAP", self.export_records_to_file, self.c_cyan, "#00c2cc", self.c_dark, width=200, height=34, radius=8)
        self.btn_exp_all.pack(side="right", padx=4)

    # ----------------------------------------------------
    # QUEUE MONITOR & SCHEDULER MECHANICS
    # ----------------------------------------------------
    def start_queue_listener_loop(self):
        """Thread-safe UI listener pipeline that injects visible values directly into data fields."""
        try:
            while True:
                task_block = self.ui_queue.get_nowait()
                msg_type = task_block.get("type")
                
                if msg_type == "status":
                    self.lbl_status.config(text=f"SYSTEM STATUS :: {task_block['text'].upper()}", foreground=task_block.get("color", self.c_cyan))
                elif msg_type == "progress":
                    self.progress_bar.config(value=task_block["value"], maximum=task_block["max"])
                elif msg_type == "data":
                    sub = task_block["subdomain"]
                    flat_ips = task_block["ips"]
                    
                    if sub not in self.master_inventory:
                        self.master_inventory[sub] = {"ips": flat_ips.split(", ")}
                        self.datagrid.insert("", "end", values=(sub, flat_ips, "Active Active Routing"))
                        self.sync_telemetry()
                        
                elif msg_type == "finished":
                    self.conclude_active_scanning_state()
                    
                self.ui_queue.task_done()
        except queue.Empty:
            pass
            
        self.root.after(40, self.start_queue_listener_loop)

    def sync_telemetry(self):
        self.lbl_discovered.config(text=str(len(self.master_inventory)))
        unique_ips = set()
        for data in self.master_inventory.values():
            for ip in data.get("ips", []): unique_ips.add(ip)
        self.lbl_active.config(text=str(len(unique_ips)))

    def execute_inline_row_copy(self, event):
        item_id = self.datagrid.focus()
        if not item_id: return
        row_values = self.datagrid.item(item_id, "values")
        if row_values:
            self.root.clipboard_clear()
            self.root.clipboard_append(row_values[0])
            self.ui_queue.put({"type": "status", "text": f"COPIED HOST BUFFER: {row_values[0]}"})

    def execute_keyboard_row_copy(self, event):
        item_id = self.datagrid.focus()
        if not item_id: return
        row_values = self.datagrid.item(item_id, "values")
        if row_values:
            self.root.clipboard_clear()
            self.root.clipboard_append(f"{row_values[0]} ({row_values[1]})")
            self.ui_queue.put({"type": "status", "text": "COPIED SELECTION KEYSTRIP DIRECTLY"})

    # ----------------------------------------------------
    # RUNTIME NETWORKING ENGINE PIPELINES
    # ----------------------------------------------------
    async def fetch_public_osint_logs(self, session, target):
        scraped = set()
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AssetHarvest/8.7"}
        
        try:
            async with session.get(f"https://jldc.me/anubis/subdomains/{target}", headers=headers, timeout=2.5) as r:
                if r.status == 200:
                    for item in await r.json():
                        item = item.strip().lower()
                        if item.endswith(target): scraped.add(item)
        except Exception: pass

        try:
            async with session.get(f"https://api.hackertarget.com/hostsearch/?q={target}", headers=headers, timeout=2.5) as r:
                if r.status == 200:
                    for line in (await r.text()).split("\n"):
                        if "," in line:
                            sub = line.split(",")[0].strip().lower()
                            if sub.endswith(target): scraped.add(sub)
        except Exception: pass
        return scraped

    async def resolve_dns_matrix(self, host):
        ips = set()
        resolver = dns.asyncresolver.Resolver()
        resolver.timeout = 0.8  
        resolver.lifetime = 0.8
        try:
            ans = await resolver.resolve(host, 'A')
            for data in ans: ips.add(str(data))
        except Exception: pass
        return sorted(list(ips))

    async def identify_wildcard_patterns(self, target):
        self.wildcard_ips.clear()
        resolver = dns.asyncresolver.Resolver()
        resolver.timeout = 1.0
        resolver.lifetime = 1.0
        try:
            ans = await resolver.resolve(f"nexus-wildcard-{secrets.token_hex(4)}.{target}", 'A')
            for rdata in ans: self.wildcard_ips.add(str(rdata))
        except Exception: pass

    async def process_target_node(self, subdomain):
        if not self.is_running: return None
        ips = await self.resolve_dns_matrix(subdomain)
        if not ips: return None
        if self.wildcard_ips and all(ip in self.wildcard_ips for ip in ips): return None
        return {"subdomain": subdomain, "ips": ips}

    async def core_coordinator(self, target):
        self.ui_queue.put({"type": "status", "text": "Mapping baseline DNS wildcard scopes..."})
        await self.identify_wildcard_patterns(target)
        
        self.ui_queue.put({"type": "status", "text": "Querying intelligence metrics maps..."})
        async with aiohttp.ClientSession() as session:
            osint_records = await self.fetch_public_osint_logs(session, target)
            
        composite_pool = {f"{prefix}.{target}" for prefix in EXTENDED_WORDLIST}
        composite_pool.update(osint_records)
        composite_pool.add(target)
        
        final_list = sorted(list(composite_pool))
        total_records = len(final_list)
        
        self.ui_queue.put({"type": "status", "text": f"Processing parallel operations ({total_records} tracks)..."})
        
        concurrency_limit = 120
        for i in range(0, total_records, concurrency_limit):
            if not self.is_running: 
                break
                
            chunk = final_list[i:i+concurrency_limit]
            tasks = [self.process_target_node(node) for node in chunk]
            results = await asyncio.gather(*tasks)
            
            for res in results:
                if res:
                    self.ui_queue.put({
                        "type": "data",
                        "subdomain": res["subdomain"],
                        "ips": ", ".join(res["ips"])
                    })
            
            self.ui_queue.put({"type": "progress", "value": min(i + concurrency_limit, total_records), "max": total_records})
            await asyncio.sleep(0.01) 
            
        self.ui_queue.put({"type": "finished"})

    # ----------------------------------------------------
    # IO DUMP EXPORT WRITERS
    # ----------------------------------------------------
    def export_subdomains_txt(self):
        if not self.master_inventory: return
        dest = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File", "*.txt")])
        if dest:
            with open(dest, "w") as f:
                for sub in sorted(self.master_inventory.keys()): f.write(f"{sub}\n")
            self.ui_queue.put({"type": "status", "text": "Exported subdomains list successfully.", "color": self.c_cyan})

    def export_ips_txt(self):
        if not self.master_inventory: return
        dest = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File", "*.txt")])
        if dest:
            unique_ips = set()
            for data in self.master_inventory.values():
                for ip in data.get("ips", []): unique_ips.add(ip)
            with open(dest, "w") as f:
                for ip in sorted(list(unique_ips)): f.write(f"{ip}\n")
            self.ui_queue.put({"type": "status", "text": "Exported unique IP addresses successfully.", "color": self.c_cyan})

    def export_records_to_file(self):
        if not self.master_inventory: return
        dest = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON File", "*.json")])
        if dest:
            with open(dest, "w") as out: json.dump(self.master_inventory, out, indent=4)

    def fire_hunting_sequence(self):
        target = self.target_input.get().strip().lower()
        if not target or not re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$", target):
            messagebox.showerror("Scope Error", "Verify domain address structural format blueprints.")
            return

        self.is_running = True
        self.btn_run.configure_state("disabled")
        self.btn_halt.configure_state("normal")
        
        for item in self.datagrid.get_children(): self.datagrid.delete(item)
        self.master_inventory.clear()
        self.sync_telemetry()
        self.progress_bar.config(value=0)

        def spin_loop():
            self.async_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.async_loop)
            self.async_loop.run_until_complete(self.core_coordinator(target))

        import threading
        threading.Thread(target=spin_loop, daemon=True).start()

    def kill_active_processes(self):
        if self.is_running:
            self.is_running = False
            self.ui_queue.put({"type": "status", "text": "Scan sequence aborted.", "color": "#d9534f"})
            self.conclude_active_scanning_state()

    def conclude_active_scanning_state(self):
        self.is_running = False
        self.btn_run.configure_state("normal")
        self.btn_halt.configure_state("disabled")

    def copy_urls_to_clipboard(self):
        items = self.datagrid.selection()
        if not items: return
        urls = [f"http://{self.datagrid.item(i, 'values')[0]}" for i in items]
        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(urls))
        self.ui_queue.put({"type": "status", "text": f"Buffered {len(urls)} targets to clipboard."})


if __name__ == "__main__":
    root = tk.Tk()
    app = CyberScanPlatform(root)
    root.mainloop()