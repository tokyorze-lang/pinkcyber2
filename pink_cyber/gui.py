import json
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import datetime
from .scanner import scan_path, YARA_AVAILABLE
from .processes import list_processes
from .monitor import start_monitor

BG = "#09090d"
PANEL = "#15151d"
PANEL2 = "#1c1c26"
PINK = "#f02bc8"
PINK2 = "#ff78e6"
TEXT = "#f4eff7"
MUTED = "#a7a0b0"
GREEN = "#6fe3b1"
RED = "#ff5b88"
LINE = "#30303c"

class PinkCyberApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pink Cyber | Security Center")
        self.root.geometry("1260x790")
        self.root.minsize(980, 650)
        self.root.configure(bg=BG)
        self.last_results = []
        self.observer = None
        self._style()
        self._build()
        self.show_dashboard()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL2, foreground=TEXT,
                        fieldbackground=PANEL2, rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background="#242431", foreground=PINK2,
                        relief="flat", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#51204b")])
        style.configure("Horizontal.TProgressbar", troughcolor="#292431",
                        background=PINK, bordercolor="#292431", lightcolor=PINK,
                        darkcolor=PINK)

    def _build(self):
        top = tk.Frame(self.root, bg="#111117", height=58)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="✦", fg=PINK, bg="#111117",
                 font=("Segoe UI", 25, "bold")).pack(side="left", padx=(22, 7))
        tk.Label(top, text="PINK CYBER", fg=TEXT, bg="#111117",
                 font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(top, text="INDEPENDENT SECURITY ENGINE  /  v1.1",
                 fg=MUTED, bg="#111117", font=("Segoe UI", 8)).pack(side="left", padx=16)
        tk.Label(top, text="● SYSTEM READY", fg=GREEN, bg="#111117",
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=24)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)
        side = tk.Frame(body, bg="#111117", width=72)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        for label, command in [
            ("▦", self.show_dashboard), ("◈", self.choose_scan),
            ("⌁", self.show_processes), ("◎", self.show_monitor),
            ("ⓘ", self.show_about)
        ]:
            b = tk.Button(side, text=label, command=command, bg="#111117",
                          fg=PINK2, activebackground="#30202f", activeforeground="white",
                          bd=0, font=("Segoe UI Symbol", 19), cursor="hand2")
            b.pack(fill="x", pady=9, ipady=7)
        tk.Label(side, text="PC", fg=PINK, bg="#111117",
                 font=("Segoe UI", 10, "bold")).pack(side="bottom", pady=20)

        self.content = tk.Frame(body, bg=BG)
        self.content.pack(side="left", fill="both", expand=True, padx=22, pady=20)
        self.status = tk.StringVar(value="Aguardando ação")
        footer = tk.Label(self.root, textvariable=self.status, anchor="w",
                          bg="#111117", fg=MUTED, padx=18, pady=7,
                          font=("Segoe UI", 8))
        footer.pack(fill="x", side="bottom")

    def clear(self):
        for child in self.content.winfo_children():
            child.destroy()

    def heading(self, title, subtitle):
        tk.Label(self.content, text=title, fg=TEXT, bg=BG,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        tk.Label(self.content, text=subtitle, fg=MUTED, bg=BG,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 17))

    def panel(self, parent, title, subtitle=None):
        frame = tk.Frame(parent, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        tk.Label(frame, text=title, fg=TEXT, bg=PANEL,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        if subtitle:
            tk.Label(frame, text=subtitle, fg=MUTED, bg=PANEL,
                     font=("Segoe UI", 8)).pack(anchor="w", padx=16, pady=(0, 10))
        return frame

    def action_button(self, parent, text, command, primary=True):
        return tk.Button(parent, text=text, command=command,
                         bg=PINK if primary else PANEL2, fg="#100b12" if primary else TEXT,
                         activebackground=PINK2, activeforeground="#100b12",
                         bd=0, padx=16, pady=10, font=("Segoe UI", 9, "bold"),
                         cursor="hand2")

    def show_dashboard(self):
        self.clear()
        self.heading("Security overview", "CENTRAL DE SEGURANÇA  /  VISÃO GERAL DO SISTEMA")
        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x")
        stats = [("ENGINE", "ACTIVE", GREEN), ("FILES SCANNED", str(len(self.last_results)), PINK2),
                 ("ALERTS", str(sum(bool(x.get("alerts")) for x in self.last_results)), RED)]
        for title, value, color in stats:
            card = self.panel(row, title, "PINK CYBER ENGINE")
            card.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=(0, 14))
            tk.Label(card, text=value, fg=color, bg=PANEL,
                     font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=16, pady=(4, 15))

        grid = tk.Frame(self.content, bg=BG)
        grid.pack(fill="both", expand=True)
        left = self.panel(grid, "Immediate actions", "Execute uma análise ou consulte a atividade do sistema")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.action_button(left, "✦  SCAN FILES / FOLDER", self.choose_scan).pack(anchor="w", padx=16, pady=(18, 8))
        self.action_button(left, "PROCESS INVENTORY", self.show_processes, False).pack(anchor="w", padx=16, pady=8)
        self.action_button(left, "LIVE FOLDER MONITOR", self.show_monitor, False).pack(anchor="w", padx=16, pady=8)
        tk.Label(left, text="Detection modules", fg=PINK2, bg=PANEL,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=16, pady=(24, 8))
        for line in ["SHA-256 file fingerprinting", "YARA rules: " + ("available" if YARA_AVAILABLE else "not installed"),
                     "Conservative file heuristics", "Process inventory (read-only)", "JSON scan reports"]:
            tk.Label(left, text="•  " + line, fg=MUTED, bg=PANEL,
                     font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=4)

        right = self.panel(grid, "Recent findings", "Resultados da última análise")
        right.pack(side="left", fill="both", expand=True)
        if not self.last_results:
            tk.Label(right, text="No scan data yet", fg=MUTED, bg=PANEL,
                     font=("Segoe UI", 12)).pack(anchor="center", expand=True, pady=55)
        else:
            for item in self.last_results[:7]:
                alerts = item.get("alerts", [])
                color = RED if alerts else GREEN
                text = Path(item["path"]).name + ("  •  ALERT" if alerts else "  •  no indicators")
                tk.Label(right, text=text, fg=color, bg=PANEL,
                         font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=7)

    def choose_scan(self):
        path = filedialog.askdirectory(title="Selecione uma pasta para analisar")
        if not path:
            path = filedialog.askopenfilename(title="Ou selecione um arquivo")
        if path:
            self.run_scan(path)

    def run_scan(self, path):
        self.clear()
        self.heading("Scanning in progress", path)
        box = self.panel(self.content, "Analysis engine", "Lendo arquivos e calculando SHA-256. Nenhum arquivo será alterado.")
        box.pack(fill="x", pady=8)
        progress = ttk.Progressbar(box, mode="determinate", maximum=100)
        progress.pack(fill="x", padx=18, pady=18)
        detail = tk.StringVar(value="Preparando análise...")
        tk.Label(box, textvariable=detail, fg=MUTED, bg=PANEL).pack(anchor="w", padx=18, pady=(0, 16))
        self.status.set("Análise em andamento...")
        def on_progress(index, total, current):
            self.root.after(0, lambda: (
                progress.configure(value=(index / max(total, 1)) * 100),
                detail.set(f"{index}/{total}  •  {current.name}")
            ))
        def worker():
            try:
                result = scan_path(Path(path), on_progress)
                report = Path.home() / "PinkCyber_Report.json"
                report.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
                self.last_results = result["results"]
                self.root.after(0, lambda: self.scan_done(result, report))
            except Exception as exc:
                self.root.after(0, lambda: messagebox.showerror("Pink Cyber", str(exc)))
                self.root.after(0, self.show_dashboard)
        threading.Thread(target=worker, daemon=True).start()

    def scan_done(self, result, report):
        s = result["summary"]
        self.status.set(f"Concluído • {s['files_scanned']} arquivos • {s['alerts']} alertas")
        messagebox.showinfo("Pink Cyber - Scan concluído",
            f"Arquivos analisados: {s['files_scanned']}\\nAlertas: {s['alerts']}\\nRelatório: {report}")
        self.show_dashboard()

    def show_processes(self):
        self.clear()
        self.heading("Process inventory", "LISTA INFORMATIVA • O PINK CYBER NÃO ENCERRA PROCESSOS")
        panel = self.panel(self.content, "Running processes", "Processos visíveis para a conta atual")
        panel.pack(fill="both", expand=True)
        tree = ttk.Treeview(panel, columns=("pid", "name", "path"), show="headings")
        for col, label, width in [("pid", "PID", 90), ("name", "PROCESS", 230), ("path", "EXECUTABLE PATH", 650)]:
            tree.heading(col, text=label)
            tree.column(col, width=width)
        tree.pack(fill="both", expand=True, padx=12, pady=12)
        def worker():
            data = list_processes()
            def fill():
                for p in data:
                    tree.insert("", "end", values=(p["pid"], p["name"], p["executable"] or "Access unavailable"))
                self.status.set(f"{len(data)} processos listados")
            self.root.after(0, fill)
        threading.Thread(target=worker, daemon=True).start()

    def show_monitor(self):
        self.clear()
        self.heading("Live folder monitor", "OBSERVA CRIAÇÃO E MODIFICAÇÃO DE ARQUIVOS EM UMA PASTA")
        panel = self.panel(self.content, "Monitoring console", "O monitoramento não bloqueia nem modifica arquivos")
        panel.pack(fill="both", expand=True)
        log = tk.Text(panel, bg="#0d0d13", fg=PINK2, insertbackground=TEXT,
                      relief="flat", height=18, font=("Consolas", 9))
        log.pack(fill="both", expand=True, padx=14, pady=14)
        def start():
            folder = filedialog.askdirectory(title="Escolha a pasta para monitorar")
            if not folder:
                return
            try:
                if self.observer:
                    self.observer.stop()
                    self.observer.join(timeout=2)
                def event_callback(kind, result):
                    def add():
                        log.insert("end", f"[{kind}] {result['path']}\\n")
                        for a in result["alerts"]:
                            log.insert("end", f"   ALERTA {a['severity'].upper()}: {a['message']}\\n")
                        log.see("end")
                    self.root.after(0, add)
                self.observer = start_monitor(folder, event_callback)
                log.insert("end", f"Monitorando: {folder}\\n")
                self.status.set("Monitoramento ativo")
            except Exception as exc:
                messagebox.showerror("Pink Cyber", str(exc))
        self.action_button(panel, "START / CHANGE FOLDER", start).pack(anchor="w", padx=14, pady=(0, 14))

    def show_about(self):
        self.clear()
        self.heading("About Pink Cyber", "INDEPENDENT EXPERIMENTAL FILE ANALYSIS ENGINE")
        panel = self.panel(self.content, "Pink Cyber 1.1.0",
            "Projeto experimental com interface desktop inspirada na referência visual enviada.")
        panel.pack(fill="x")
        for line in [
            "• SHA-256: calcula a impressão digital dos arquivos.",
            "• YARA: executa regras locais quando o módulo está disponível.",
            "• Heurísticas: sinaliza alguns padrões simples, sem afirmar que são malware.",
            "• Processos: apenas inventário; nenhum processo é encerrado.",
            "• Monitor: observa eventos em pastas escolhidas.",
            "• Relatórios: salva PinkCyber_Report.json na pasta do usuário."
        ]:
            tk.Label(panel, text=line, fg=MUTED, bg=PANEL,
                     font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=7)
        tk.Label(panel, text="IMPORTANTE: não é um antivírus comercial nem proteção em tempo real de sistema.",
                 fg=RED, bg=PANEL, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=16)

    def close(self):
        if self.observer:
            self.observer.stop()
            self.observer.join(timeout=2)
        self.root.destroy()

def main():
    root = tk.Tk()
    app = PinkCyberApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
