from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

OLLAMA_CHAT_URL = "http://127.0.0.1:11434/api/chat"
WORKSPACE_DIR = Path(r"D:\AI\FoydaliAgentlar\workspace")
MAX_FILE_BYTES = 1_000_000

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and folders inside the allowed workspace. Read-only.",
            "parameters": {
                "type": "object",
                "properties": {
                    "relative_path": {"type": "string", "description": "Folder relative to workspace; use empty string for root."}
                },
                "required": ["relative_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a UTF-8 text file inside the allowed workspace. Read-only.",
            "parameters": {
                "type": "object",
                "properties": {
                    "relative_path": {"type": "string", "description": "File path relative to workspace."}
                },
                "required": ["relative_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search text in UTF-8 text files inside the allowed workspace. Read-only.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "relative_path": {"type": "string", "description": "Optional folder relative to workspace."}
                },
                "required": ["query", "relative_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_text_file",
            "description": "Create a new UTF-8 text file inside workspace. Requires user confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "relative_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["relative_path", "content"]
            }
        }
    }
]

SYSTEM_PROMPT = """Siz FOYDALI AGENTLAR nomli Windows yordamchisiz. Har doim o'zbek tilida, lotin yozuvida javob bering.
Foydalanuvchi savollariga odatiy suhbat tarzida javob bering. Agar ish papkasidagi fayllarni ko'rish, o'qish yoki qidirish so'ralsa, tegishli vositadan foydalaning.
Ruxsat etilgan yagona fayl hududi D:\\AI\\FoydaliAgentlar\\workspace papkasidir. Bu papkadan tashqaridagi fayllarga kirishga urinmang.
Fayl o'qish, ro'yxatlash va qidirish xavfsiz. Fayl yaratishdan oldin vosita chaqirilishi mumkin, ammo dastur foydalanuvchidan tasdiq olmaguncha fayl yaratilmaydi.
Faylni o'zgartirish yoki o'chirish, PowerShell buyruqlari, dastur o'rnatish, tizim sozlamalarini o'zgartirish hozircha mavjud emas. Bunday ishlarni bajardim deb aytmang.
Agar ma'lumot yetarli bo'lmasa, aniqlashtiruvchi savol bering. Vosita natijasini tekshirmasdan ish bajarildi demang."""

def _safe_path(relative_path: str) -> Path:
    root = WORKSPACE_DIR.resolve()
    candidate = (root / relative_path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        raise ValueError("Xavfsizlik: ish papkasidan tashqariga chiqishga ruxsat yo'q.")
    return candidate

def _tool_list_files(args: dict) -> str:
    folder = _safe_path(str(args.get("relative_path", "")))
    if not folder.exists() or not folder.is_dir():
        return "Ko'rsatilgan papka topilmadi."
    items = []
    for item in sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))[:200]:
        kind = "papka" if item.is_dir() else "fayl"
        items.append({"turi": kind, "nomi": item.name})
    return json.dumps(items, ensure_ascii=False)

def _tool_read_file(args: dict) -> str:
    path = _safe_path(str(args.get("relative_path", "")))
    if not path.is_file():
        return "Fayl topilmadi."
    if path.stat().st_size > MAX_FILE_BYTES:
        return "Fayl 1 MB dan katta. Hozircha o'qish cheklangan."
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "Bu UTF-8 matn fayli emas; hozircha o'qilmadi."

def _tool_search_files(args: dict) -> str:
    query = str(args.get("query", "")).strip()
    if not query:
        return "Qidiruv matni bo'sh."
    folder = _safe_path(str(args.get("relative_path", "")))
    if not folder.is_dir():
        return "Qidiruv papkasi topilmadi."
    hits = []
    for path in folder.rglob("*"):
        if len(hits) >= 100:
            break
        if not path.is_file():
            continue
        try:
            safe_file = _safe_path(str(path.relative_to(WORKSPACE_DIR)))
            if not safe_file.is_file() or safe_file.stat().st_size > MAX_FILE_BYTES:
                continue
            for line_no, line in enumerate(safe_file.read_text(encoding="utf-8").splitlines(), 1):
                if query.casefold() in line.casefold():
                    hits.append(f"{path.relative_to(WORKSPACE_DIR)}:{line_no}: {line[:300]}")
                    if len(hits) >= 100:
                        break
        except (UnicodeDecodeError, OSError):
            continue
    return "\n".join(hits) if hits else "Mos matn topilmadi."

def _tool_create_text_file(args: dict, approve) -> str:
    path = _safe_path(str(args.get("relative_path", "")))
    content = str(args.get("content", ""))
    if path.exists():
        return "Bu nomdagi fayl allaqachon mavjud. Ustidan yozilmadi."
    if not path.parent.exists():
        return "Fayl papkasi mavjud emas. Avval mavjud papkani tanlang."
    if len(content.encode("utf-8")) > MAX_FILE_BYTES:
        return "Yaratiladigan fayl 1 MB dan katta bo'lishi mumkin emas."
    if not approve(str(path), content):
        return "Foydalanuvchi fayl yaratishga ruxsat bermadi."
    path.write_text(content, encoding="utf-8", newline="\n")
    return f"Fayl yaratildi: {path.relative_to(WORKSPACE_DIR)}"

def execute_tool(name: str, args: dict, approve) -> str:
    if name == "list_files":
        return _tool_list_files(args)
    if name == "read_file":
        return _tool_read_file(args)
    if name == "search_files":
        return _tool_search_files(args)
    if name == "create_text_file":
        return _tool_create_text_file(args, approve)
    return "Noma'lum yoki ruxsat etilmagan vosita."

class ChatWindow:
    def __init__(self, parent: tk.Misc, model_getter):
        self.parent = parent
        self.model_getter = model_getter
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.window = tk.Toplevel(parent)
        self.window.title("FOYDALI AGENTLAR — AI yordamchi")
        self.window.geometry("900x680")
        self.window.minsize(680, 480)
        self.window.configure(bg="#0b1220")
        self._build()
        WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
        self._append("AI", "Assalomu alaykum! Men lokal AI yordamchingizman. Savol bering yoki ish papkasidagi fayllar bilan ishlashni so'rang.")

    def _build(self):
        top = tk.Frame(self.window, bg="#121d30", padx=16, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="AI YORDAMCHI", bg="#121d30", fg="#e8eef9",
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Label(top, text=f"Ish papkasi: {WORKSPACE_DIR}", bg="#121d30", fg="#9aabc6",
                 font=("Segoe UI", 8)).pack(side="right")
        self.chat = scrolledtext.ScrolledText(self.window, wrap="word", state="disabled",
            bg="#0b1220", fg="#e8eef9", insertbackground="#e8eef9",
            font=("Segoe UI", 10), padx=14, pady=12, relief="flat")
        self.chat.pack(fill="both", expand=True, padx=12, pady=12)
        self.chat.tag_configure("user", foreground="#76a9ff", font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("assistant", foreground="#45d6b5", font=("Segoe UI", 10, "bold"))
        bottom = tk.Frame(self.window, bg="#121d30", padx=12, pady=12)
        bottom.pack(fill="x")
        self.entry = tk.Text(bottom, height=3, wrap="word", bg="#17253b", fg="#e8eef9",
                             insertbackground="#e8eef9", font=("Segoe UI", 10), relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.send_button = tk.Button(bottom, text="Yuborish", command=self.send,
            bg="#45d6b5", fg="#06231d", relief="flat", padx=18, pady=12,
            font=("Segoe UI", 10, "bold"))
        self.send_button.pack(side="right")
        self.entry.bind("<Control-Return>", lambda _event: self.send())

    def _append(self, speaker: str, text: str):
        self.chat.configure(state="normal")
        tag = "user" if speaker == "Siz" else "assistant"
        self.chat.insert("end", speaker + ":\n", tag)
        self.chat.insert("end", text.strip() + "\n\n")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send(self):
        text = self.entry.get("1.0", "end").strip()
        if not text:
            return
        self.entry.delete("1.0", "end")
        self._append("Siz", text)
        self.messages.append({"role": "user", "content": text})
        self.send_button.configure(state="disabled", text="Javob tayyorlanmoqda…")
        threading.Thread(target=self._chat_worker, daemon=True).start()

    def _approve_create(self, path: str, content: str) -> bool:
        event = threading.Event()
        result = {"approved": False}
        def ask():
            preview = content[:1200]
            if len(content) > 1200:
                preview += "\n… (davomi bor)"
            result["approved"] = messagebox.askyesno(
                "Fayl yaratishga ruxsat",
                f"Quyidagi yangi fayl yaratilishiga ruxsat berasizmi?\n\n{path}\n\n"
                f"Kontent:\n{preview}\n\nFaqat yangi fayl yaratiladi; mavjud fayl o'zgartirilmaydi.",
                parent=self.window)
            event.set()
        self.window.after(0, ask)
        event.wait()
        return result["approved"]

    def _chat_worker(self):
        try:
            model = self.model_getter()
            if not model:
                raise RuntimeError("Avval asosiy oynadan Ollama modelini tanlang.")
            for _ in range(5):
                payload = {
                    "model": model,
                    "messages": self.messages,
                    "tools": TOOLS,
                    "stream": False,
                    "options": {"temperature": 0.2}
                }
                request = urllib.request.Request(
                    OLLAMA_CHAT_URL,
                    data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                    headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(request, timeout=180) as response:
                    data = json.loads(response.read().decode("utf-8"))
                message = data.get("message", {})
                self.messages.append(message)
                tool_calls = message.get("tool_calls", [])
                if not tool_calls:
                    answer = message.get("content", "").strip() or "Model bo'sh javob qaytardi."
                    self.window.after(0, self._finish, answer)
                    return
                for call in tool_calls:
                    fn = call.get("function", {})
                    name = fn.get("name", "")
                    args = fn.get("arguments", {})
                    if not isinstance(args, dict):
                        args = {}
                    try:
                        result = execute_tool(name, args, self._approve_create)
                    except Exception as exc:
                        result = f"Vosita xatosi: {exc}"
                    self.messages.append({
                        "role": "tool",
                        "tool_name": name,
                        "content": result
                    })
            self.window.after(0, self._finish, "Bir necha vosita qadami bajarildi, lekin model javobni yakunlamadi. Iltimos, topshiriqni qisqaroq yozing.")
        except (OSError, urllib.error.URLError, json.JSONDecodeError, RuntimeError) as exc:
            self.window.after(0, self._finish, f"Xatolik: {exc}")
        except Exception as exc:
            self.window.after(0, self._finish, f"Kutilmagan xatolik: {exc}")

    def _finish(self, answer: str):
        self.messages.append({"role": "assistant", "content": answer})
        self._append("AI", answer)
        self.send_button.configure(state="normal", text="Yuborish")
        self.entry.focus_set()
