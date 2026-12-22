import subprocess, sys, time, threading, urllib.request

def start_api():
    return subprocess.Popen([sys.executable, '-m', 'uvicorn', 'jarvis.api:app', '--host', '127.0.0.1', '--port', '8000'])

if __name__ == '__main__':
    proc = start_api()
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=1); break
            except Exception: time.sleep(0.5)
        from desktop.app import JarvisDesktop
        import tkinter as tk
        root = tk.Tk(); JarvisDesktop(root); root.mainloop()
    finally:
        proc.terminate()
