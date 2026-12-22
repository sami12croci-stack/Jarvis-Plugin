import asyncio
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import httpx

API = 'http://127.0.0.1:8000'

class JarvisDesktop:
    def __init__(self, root):
        self.root = root
        root.title('JARVIS AI · Multi-Model')
        root.geometry('860x650')
        root.minsize(680, 500)
        self.messages = []
        self.auto = tk.BooleanVar(value=True)
        self.model = tk.StringVar(value='')

        top = ttk.Frame(root, padding=12); top.pack(fill='x')
        ttk.Label(top, text='JARVIS AI', font=('Segoe UI', 18, 'bold')).pack(side='left')
        ttk.Checkbutton(top, text='Scelta automatica del modello', variable=self.auto).pack(side='right')
        bar = ttk.Frame(root, padding=(12, 0, 12, 8)); bar.pack(fill='x')
        ttk.Label(bar, text='Modello manuale (facoltativo):').pack(side='left')
        ttk.Entry(bar, textvariable=self.model).pack(side='left', fill='x', expand=True, padx=8)
        self.output = tk.Text(root, wrap='word', state='disabled', font=('Segoe UI', 10), padx=12, pady=12)
        self.output.pack(fill='both', expand=True, padx=12, pady=4)
        bottom = ttk.Frame(root, padding=12); bottom.pack(fill='x')
        self.entry = ttk.Entry(bottom); self.entry.pack(side='left', fill='x', expand=True)
        self.entry.bind('<Return>', lambda _e: self.send())
        ttk.Button(bottom, text='Invia', command=self.send).pack(side='left', padx=(8, 0))
        self.status = ttk.Label(root, text='Pronto · Configura OPENROUTER_API_KEY nel file .env', padding=(12, 0, 12, 8))
        self.status.pack(anchor='w')

    def append(self, who, text):
        self.output.configure(state='normal')
        self.output.insert('end', f'{who}\n{text}\n\n')
        self.output.see('end')
        self.output.configure(state='disabled')

    def send(self):
        question = self.entry.get().strip()
        if not question: return
        self.entry.delete(0, 'end')
        self.append('TU', question)
        self.messages.append({'role': 'user', 'content': question})
        self.status.config(text='JARVIS sta elaborando…')
        threading.Thread(target=self._request, daemon=True).start()

    def _request(self):
        try:
            body = {'messages': self.messages.copy(), 'auto': self.auto.get(), 'model': self.model.get().strip() or None}
            r = httpx.post(f'{API}/v1/chat', json=body, timeout=130)
            r.raise_for_status(); data = r.json()
            answer = data.get('content') or '(Risposta vuota)'
            self.messages.append(data.get('assistant_message') or {'role': 'assistant', 'content': answer})
            self.root.after(0, lambda: self.append(f"JARVIS · {data.get('task')} · {data.get('model')}", answer))
            self.root.after(0, lambda: self.status.config(text='Pronto'))
        except Exception as exc:
            self.root.after(0, lambda: self.append('ERRORE', str(exc)))
            self.root.after(0, lambda: self.status.config(text='Errore di connessione o configurazione'))

if __name__ == '__main__':
    root = tk.Tk(); JarvisDesktop(root); root.mainloop()
