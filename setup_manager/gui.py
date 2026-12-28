"""Tkinter front end; delegates all project operations to the existing public modules."""
import argparse
import json
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from .core import inspect_project, read_manifest
from .dependencies import prepare_environment
from .email_adapter import check_email, configure_email


def supports_email(manifest_path):
    _, data = read_manifest(manifest_path)
    return 'email_service' in data.get('modules', [])


class SetupWindow:
    def __init__(self, master, manifest):
        self.master = master
        self.manifest = str(Path(manifest).resolve())
        self.busy = False
        master.title('Finance Setup Manager v0.4')
        master.geometry('740x510')
        master.minsize(620, 420)
        frame = ttk.Frame(master, padding=18)
        frame.pack(fill='both', expand=True)
        self.heading = ttk.Label(frame, text='Setup Manager', font=('Segoe UI', 17, 'bold'))
        self.heading.pack(anchor='w')
        self.location = ttk.Label(frame, text=self.manifest, wraplength=690)
        self.location.pack(anchor='w', pady=(2, 12))
        buttons = ttk.Frame(frame)
        buttons.pack(fill='x', pady=(0, 12))
        self.controls = []
        for label, callback in [('Check status', self.refresh), ('Plan dependencies', self.plan),
                                ('Prepare dependencies', self.install), ('Check email', self.check_email),
                                ('Configure email', self.configure_email)]:
            btn = ttk.Button(buttons, text=label, command=callback)
            btn.pack(side='left', padx=(0, 6), pady=3)
            self.controls.append(btn)
        self.output = tk.Text(frame, height=18, wrap='word', state='disabled', font=('Consolas', 10))
        self.output.pack(fill='both', expand=True)
        self.status = ttk.Label(frame, text='Ready')
        self.status.pack(anchor='w', pady=(8, 0))
        try:
            enabled = supports_email(self.manifest)
            if not enabled:
                for btn in self.controls[-2:]: btn.configure(state='disabled')
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.write(f'Manifest error: {exc}')
        self.refresh()

    def write(self, text):
        self.output.configure(state='normal')
        self.output.delete('1.0', 'end')
        self.output.insert('end', text)
        self.output.configure(state='disabled')

    def run(self, label, operation):
        if self.busy: return
        self.busy = True
        for btn in self.controls: btn.configure(state='disabled')
        self.status.configure(text=label + '...')
        def worker():
            try:
                result = operation()
                self.master.after(0, lambda: self.finish(label, result, None))
            except Exception as exc:
                self.master.after(0, lambda e=str(exc): self.finish(label, None, e))
        threading.Thread(target=worker, daemon=True).start()

    def finish(self, label, result, error):
        self.busy = False
        for btn in self.controls: btn.configure(state='normal')
        try:
            if not supports_email(self.manifest):
                for btn in self.controls[-2:]: btn.configure(state='disabled')
        except (OSError, ValueError, TypeError, KeyError):
            pass
        self.status.configure(text='Error' if error else 'Completed: ' + label)
        if error:
            self.write('ERROR: ' + error)
            messagebox.showerror('Setup Manager', error, parent=self.master)
        else:
            self.write(json.dumps(result, ensure_ascii=False, indent=2))

    def refresh(self):
        self.run('Check status', lambda: inspect_project(self.manifest))

    def plan(self):
        def action():
            _, m = read_manifest(self.manifest)
            result = inspect_project(self.manifest)
            return prepare_environment(result['project_root'], m.get('requirements_file', 'requirements.txt'), m['python_version'], apply=False)
        self.run('Plan dependencies', action)

    def install(self):
        if not messagebox.askyesno('Prepare dependencies', 'Create a project virtual environment and install approved packages if missing?\n\nExisting environments will not be modified.', parent=self.master):
            return
        def action():
            _, m = read_manifest(self.manifest)
            result = inspect_project(self.manifest)
            return prepare_environment(result['project_root'], m.get('requirements_file', 'requirements.txt'), m['python_version'], apply=True)
        self.run('Prepare dependencies', action)

    def check_email(self):
        self.run('Check email', lambda: check_email(self.manifest))

    def configure_email(self):
        # Email Service owns its UI; do not duplicate its editor here.
        # Tkinter dialogs must run on the main UI thread.
        if self.busy: return
        self.status.configure(text='Configuring email...')
        self.master.update_idletasks()
        try:
            result = configure_email(self.manifest)
            self.write(json.dumps(result, ensure_ascii=False, indent=2))
            self.status.configure(text='Completed: Configure email')
        except Exception as exc:
            self.write('ERROR: ' + str(exc))
            self.status.configure(text='Error')
            messagebox.showerror('Setup Manager', str(exc), parent=self.master)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Setup Manager GUI')
    parser.add_argument('--manifest', required=True)
    args = parser.parse_args(argv)
    root = tk.Tk()
    SetupWindow(root, args.manifest)
    root.mainloop()


if __name__ == '__main__':
    main()
