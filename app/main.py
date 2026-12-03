from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from chat_window import ChatWindow

APP_NAME = "FOYDALI AGENTLAR"
BACKEND_DIR = Path(r"D:\AI\Agents\win-agent")
DATA_DIR = Path(r"D:\AI\FoydaliAgentlar\data")
WORKSPACE_DIR = Path(r"D:\AI\FoydaliAgentlar\workspace")
OLLAMA_URL = "http://127.0.0.1:11434"
WEB_URL = "http://127.0.0.1:8787"
DEFAULT_MODEL = "qwen2.5:3b-16k"

BG = "#0b1220"
PANEL = "#121d30"
PANEL_ALT = "#17253b"
TEXT = "#e8eef9"
MUTED = "#9aabc6"
ACCENT = "#45d6b5"
BLUE = "#76a9ff"
RED = "#ff7185"


def http_json(url: str, timeout: float = 2.5):
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


class AgentLauncher:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.process: subprocess.Popen | None = None
        self.log_handle = None
        self.models: list[str] = []
        self.chat_window = None
        self.root.title(f"{APP_NAME} — Windows AI boshqaruvchisi")
        self.root.geometry("820x590")
        self.root.minsize(720, 520)
        self.root.configure(bg=BG)
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TCombobox", fieldbackground=PANEL_ALT, background=PANEL_ALT,
                             foreground=TEXT, arrowcolor=TEXT, padding=8)
        self.style.map("TCombobox", fieldbackground=[("readonly", PANEL_ALT)],
                       foreground=[("readonly", TEXT)])
        self._build()
        self.refresh_status()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build(self):
        outer = tk.Frame(self.root, bg=BG, padx=26, pady=22)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=BG)
        header.pack(fill="x")
        tk.Label(header, text="FOYDALI AGENTLAR", bg=BG, fg=TEXT,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        tk.Label(header, text="Windows uchun yagona AI boshqaruv markazi",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 0))

        status = tk.Frame(outer, bg=PANEL, padx=18, pady=15)
        status.pack(fill="x", pady=(22, 14))
        tk.Label(status, text="TIZIM HOLATI", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.status_text = tk.Label(status, text="Tekshirilmoqda…", bg=PANEL, fg=TEXT,
                                    font=("Segoe UI", 12, "bold"))
        self.status_text.pack(anchor="w", pady=(5, 0))
        self.detail_text = tk.Label(status, text="", bg=PANEL, fg=MUTED,
                                    font=("Segoe UI", 9), justify="left")
        self.detail_text.pack(anchor="w", pady=(5, 0))

        model_card = tk.Frame(outer, bg=PANEL, padx=18, pady=16)
        model_card.pack(fill="x", pady=(0, 14))
        tk.Label(model_card, text="LOKAL AI MODELI", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        row = tk.Frame(model_card, bg=PANEL)
        row.pack(fill="x", pady=(10, 0))
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        self.model_box = ttk.Combobox(row, textvariable=self.model_var, state="readonly")
        self.model_box.pack(side="left", fill="x", expand=True)
        tk.Button(row, text="Modellarni yangilash", command=self.refresh_models,
                  bg=PANEL_ALT, fg=TEXT, activebackground="#233650",
                  activeforeground=TEXT, relief="flat", padx=13, pady=8,
                  font=("Segoe UI", 9)).pack(side="left", padx=(10, 0))
        self.ollama_text = tk.Label(model_card, text="Ollama holati: tekshirilmagan",
                                    bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        self.ollama_text.pack(anchor="w", pady=(8, 0))

        backend = tk.Frame(outer, bg=PANEL, padx=18, pady=16)
        backend.pack(fill="x", pady=(0, 14))
        tk.Label(backend, text="AGENT BOSHQARUVI", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        buttons = tk.Frame(backend, bg=PANEL)
        buttons.pack(fill="x", pady=(12, 0))
        tk.Button(buttons, text="AI yordamchi", command=self.open_chat,
            bg=BLUE, fg="#08172d", activebackground="#9bc0ff", relief="flat",
            padx=15, pady=10, font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 9))
        self.start_button = tk.Button(buttons, text="Agentni ishga tushirish",
            command=self.start_agent, bg=ACCENT, fg="#06231d",
            activebackground="#63e4c5", relief="flat", padx=15, pady=10,
            font=("Segoe UI", 10, "bold"))
        self.start_button.pack(side="left")
        tk.Button(buttons, text="Boshqaruv panelini ochish", command=self.open_panel,
            bg=PANEL_ALT, fg=TEXT, activebackground="#233650", activeforeground=TEXT,
            relief="flat", padx=15, pady=10, font=("Segoe UI", 9)).pack(side="left", padx=9)
        tk.Button(buttons, text="To‘xtatish", command=self.stop_agent,
            bg="#3a2030", fg="#ffdce2", activebackground="#583044",
            relief="flat", padx=15, pady=10, font=("Segoe UI", 9)).pack(side="left")
        self.agent_text = tk.Label(backend, text=f"Agent manzili: {BACKEND_DIR}",
                                   bg=PANEL, fg=MUTED, font=("Segoe UI", 8))
        self.agent_text.pack(anchor="w", pady=(12, 0))

        note = tk.Frame(outer, bg=PANEL_ALT, padx=16, pady=13)
        note.pack(fill="x", pady=(0, 12))
        tk.Label(note, text="XAVFSIZLIK", bg=PANEL_ALT, fg=BLUE,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(note, text="Dastlabki ish rejimi: alohida ish papkasi va lokal model. "
                 "Faylni o‘zgartirish, o‘chirish yoki tizim buyruqlarini bajarishdan oldin "
                 "agent tasdiq so‘rashi kerak. Avtomatik tasdiqlash yoqilmagan.",
                 bg=PANEL_ALT, fg=TEXT, font=("Segoe UI", 9),
                 justify="left", wraplength=720).pack(anchor="w", pady=(5, 0))

        footer = tk.Frame(outer, bg=BG)
        footer.pack(fill="x", side="bottom")
        tk.Label(footer, text="win-agent 2.7.0 by @zhoubingxuan (Apache-2.0)  •  Lokal Ollama",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(side="left")
        tk.Button(footer, text="Holatni tekshirish", command=self.refresh_status,
                  bg=BG, fg=BLUE, activebackground=BG, relief="flat",
                  font=("Segoe UI", 9)).pack(side="right")

    def refresh_status(self):
        node = shutil.which("node")
        git = shutil.which("git")
        backend_ok = (BACKEND_DIR / "package.json").exists()
        details = [
            f"Node.js: {'topildi' if node else 'topilmadi'}",
            f"Git: {'topildi' if git else 'topilmadi'}",
            f"win-agent: {'o‘rnatilgan' if backend_ok else 'hali o‘rnatilmagan'}",
        ]
        self.detail_text.config(text="   •   ".join(details))
        if backend_ok and node:
            self.status_text.config(text="Ishga tushirishga tayyor", fg=ACCENT)
        else:
            self.status_text.config(text="Dastlabki sozlash kerak", fg=RED)
        self.refresh_models()

    def refresh_models(self):
        try:
            data = http_json(f"{OLLAMA_URL}/api/tags")
            self.models = [item.get("name", "") for item in data.get("models", []) if item.get("name")]
            self.model_box["values"] = self.models
            if self.models:
                current = self.model_var.get()
                self.model_var.set(current if current in self.models else
                                   (DEFAULT_MODEL if DEFAULT_MODEL in self.models else self.models[0]))
                self.ollama_text.config(text=f"Ollama: ulangan  •  {len(self.models)} ta model topildi",
                                        fg=ACCENT)
            else:
                self.ollama_text.config(text="Ollama ulangan, lekin model topilmadi", fg=RED)
        except (OSError, ValueError, urllib.error.URLError):
            self.models = []
            self.model_box["values"] = []
            self.ollama_text.config(text="Ollama bilan aloqa yo‘q. Ollama ishga tushganini tekshiring.",
                                    fg=RED)

    def start_agent(self):
        if self.process and self.process.poll() is None:
            messagebox.showinfo(APP_NAME, "Agent allaqachon ishga tushgan.")
            self.open_panel()
            return
        if not (BACKEND_DIR / "package.json").exists():
            messagebox.showerror(APP_NAME,
                "win-agent topilmadi.\nAvval scripts\\setup.ps1 faylini ishga tushiring.")
            return
        if not shutil.which("npm"):
            messagebox.showerror(APP_NAME, "Node.js/npm topilmadi. Node.js 20.3 yoki yangiroq versiya kerak.")
            return
        if not self.model_var.get():
            messagebox.showerror(APP_NAME, "Avval Ollama modelini tanlang.")
            return

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
        (DATA_DIR / "logs").mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        env.update({
            "OPENAI_BASE_URL": f"{OLLAMA_URL}/v1",
            "OPENAI_API_KEY": "ollama",
            "AGENT_MODEL": self.model_var.get(),
            "AGENT_LANGUAGE": "en",
            "AGENT_WEB_PORT": "8787",
            "AGENT_WORKDIR": str(WORKSPACE_DIR),
            "AGENT_DATA_DIR": str(DATA_DIR),
        })
        try:
            self.log_handle = open(DATA_DIR / "logs" / "win-agent.log", "a", encoding="utf-8")
            self.process = subprocess.Popen(
                ["npm", "run", "web"], cwd=BACKEND_DIR, env=env,
                stdout=self.log_handle, stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
            )
            self.status_text.config(text="Agent ishga tushmoqda…", fg=BLUE)
            self.root.after(1200, self._check_process)
            threading.Thread(target=self._wait_for_server, daemon=True).start()
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"Agentni ishga tushirib bo‘lmadi:\n{exc}")

    def _check_process(self):
        if self.process and self.process.poll() is None:
            self.status_text.config(text="Agent jarayoni ishlayapti", fg=ACCENT)
        elif self.process:
            self.status_text.config(text="Agent ishga tushmadi — log faylini tekshiring", fg=RED)

    def _wait_for_server(self):
        for _ in range(30):
            if not self.process or self.process.poll() is not None:
                break
            try:
                with urllib.request.urlopen(WEB_URL, timeout=1):
                    self.root.after(0, self._server_ready)
                    return
            except (OSError, urllib.error.URLError):
                time.sleep(1)
        self.root.after(0, self._server_unavailable)

    def _server_ready(self):
        self.status_text.config(text="Agent tayyor — boshqaruv paneli ochildi", fg=ACCENT)
        webbrowser.open(WEB_URL)

    def _server_unavailable(self):
        self.status_text.config(text="Panel javob bermadi — log faylini tekshiring", fg=RED)

    def open_chat(self):
        if self.chat_window is not None and self.chat_window.window.winfo_exists():
            self.chat_window.window.lift()
            return
        self.chat_window = ChatWindow(self.root, lambda: self.model_var.get())

    def open_panel(self):
        webbrowser.open(WEB_URL)

    def stop_agent(self):
        if not self.process or self.process.poll() is not None:
            self.status_text.config(text="Agent hozir ishlamayapti", fg=MUTED)
            return
        try:
            subprocess.run(["taskkill", "/PID", str(self.process.pid), "/T", "/F"],
                           capture_output=True, text=True, timeout=8)
            self.process = None
            self.status_text.config(text="Agent to‘xtatildi", fg=MUTED)
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror(APP_NAME, f"To‘xtatishda xatolik:\n{exc}")
        finally:
            if self.log_handle:
                self.log_handle.close()
                self.log_handle = None

    def close(self):
        if self.process and self.process.poll() is None:
            if messagebox.askyesno(APP_NAME, "Agentni ham to‘xtatib, dasturdan chiqasizmi?"):
                self.stop_agent()
            else:
                self.root.destroy()
                return
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    AgentLauncher(window)
    window.mainloop()
