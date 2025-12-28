import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import threading
import os

class PythonVM:
    def __init__(self, root):
        self.root = root
        self.root.title("Python VM Manager (Windows XP Optimized)")
        self.root.geometry("550x450")
        self.root.resizable(False, False)

        # Variables to store user input
        self.qemu_dir = tk.StringVar()
        self.iso_path = tk.StringVar()
        self.ram_size = tk.StringVar(value="1024")

        # --- UI Design ---
        main_frame = tk.Frame(root, padx=20, pady=20)
        main_frame.pack(expand=True, fill="both")

        tk.Label(main_frame, text="Python Virtual Machine", font=("Arial", 18, "bold")).pack(pady=(0, 20))

        # 1. QEMU Folder Path
        tk.Label(main_frame, text="1. QEMU Installation Folder:", font=("Arial", 10, "bold")).pack(anchor="w")
        tk.Label(main_frame, text="(Where qemu-system-x86_64.exe is located)", fg="gray", font=("Arial", 8)).pack(anchor="w")
        q_frame = tk.Frame(main_frame)
        q_frame.pack(fill="x", pady=(5, 15))
        tk.Entry(q_frame, textvariable=self.qemu_dir).pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(q_frame, text="Browse", command=self.browse_qemu).pack(side="right")

        # 2. ISO File Selection
        tk.Label(main_frame, text="2. Select OS ISO (Windows XP):", font=("Arial", 10, "bold")).pack(anchor="w")
        i_frame = tk.Frame(main_frame)
        i_frame.pack(fill="x", pady=(5, 15))
        tk.Entry(i_frame, textvariable=self.iso_path).pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(i_frame, text="Browse", command=self.browse_iso).pack(side="right")

        # 3. RAM Settings
        tk.Label(main_frame, text="3. RAM Amount (MB):", font=("Arial", 10, "bold")).pack(anchor="w")
        tk.Entry(main_frame, textvariable=self.ram_size, width=15).pack(anchor="w", pady=5)

        # 4. Boot Button
        self.boot_btn = tk.Button(main_frame, text="🚀 BOOT VIRTUAL MACHINE", 
                                  bg="#2ecc71", fg="white", font=("Arial", 12, "bold"),
                                  height=2, command=self.start_vm_thread)
        self.boot_btn.pack(fill="x", pady=20)

        tk.Label(main_frame, text="Note: Press Ctrl+Alt to release mouse from VM", fg="blue", font=("Arial", 8, "italic")).pack()

    def browse_qemu(self):
        path = filedialog.askdirectory(title="Select QEMU Folder")
        if path:
            self.qemu_dir.set(path)

    def browse_iso(self):
        path = filedialog.askopenfilename(title="Select ISO File", filetypes=[("ISO files", "*.iso")])
        if path:
            self.iso_path.set(path)

    def run_vm(self):
        q_dir = self.qemu_dir.get()
        iso = self.iso_path.get()
        ram = self.ram_size.get()

        # Basic Validation
        if not q_dir or not iso:
            messagebox.showerror("Error", "Please select both the QEMU folder and an ISO file!")
            return

        # Path Setup (Handles Windows .exe extension)
        exe_name = "qemu-system-x86_64.exe" if os.name == 'nt' else "qemu-system-x86_64"
        full_path = os.path.join(q_dir, exe_name)

        if not os.path.exists(full_path):
            messagebox.showerror("Error", f"Could not find {exe_name} in the selected folder!")
            return

        # THE BOOT COMMAND (Modern QEMU Syntax)
        # -audiodev dsound: connects QEMU to Windows Sound System
        # -device AC97: provides the virtual sound card XP needs
        # -net nic,model=rtl8139: provides the network card XP has drivers for
        cmd = [
            full_path,
            "-cdrom", iso,
            "-m", ram,
            "-boot", "d",
            "-vga", "std",
            "-net", "nic,model=rtl8139",
            "-net", "user",
            "-audiodev", "dsound,id=snd0",
            "-device", "AC97,audiodev=snd0",
            "-rtc", "base=localtime"
        ]

        try:
            self.boot_btn.config(state="disabled", text="VM RUNNING...")
            
            # Use subprocess to run the VM
            process = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            
            # Wait for process to finish or capture errors
            stdout, stderr = process.communicate()
            
            if process.returncode != 0 and stderr:
                messagebox.showerror("QEMU Error", stderr)

        except Exception as e:
            messagebox.showerror("Launch Error", str(e))
        finally:
            self.boot_btn.config(state="normal", text="🚀 BOOT VIRTUAL MACHINE")

    def start_vm_thread(self):
        # We run the VM in a thread so the Python window doesn't freeze
        vm_thread = threading.Thread(target=self.run_vm, daemon=True)
        vm_thread.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = PythonVM(root)
    root.mainloop()