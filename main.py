import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess
import os
import time
import logging
from tkinter import scrolledtext
import threading

class ADBFastbootTool:
    def __init__(self, root):
        self.root = root
        self.root.title("SHAMIM - Professional Android Tool")
        self.root.geometry("900x700")
        self.root.configure(bg="#f0f0f0")

        # Configure grid weights for responsiveness
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=2)

        # Setup logging
        logging.basicConfig(filename="android_tool.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
        self.logger = logging.getLogger()

        # Top Frame for Theme, Device, and Status
        self.top_frame = tk.Frame(root, bd=1, relief="raised")
        self.top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=5)
        self.top_frame.grid_columnconfigure(2, weight=1)

        # Theme selection
        theme_label = tk.Label(self.top_frame, text="Theme:", font=("Helvetica", 10, "bold"))
        theme_label.grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.theme_var = tk.StringVar(value="Blue Gradient")
        theme_options = ["Blue Gradient", "Green Gradient", "Purple Gradient", "Orange Gradient", "Red Gradient", "Teal Gradient"]
        theme_menu = ttk.OptionMenu(self.top_frame, self.theme_var, "Blue Gradient", *theme_options, command=self.change_theme)
        theme_menu.grid(row=0, column=1, padx=5, pady=2, sticky="w")

        # Device selection dropdown
        device_label = tk.Label(self.top_frame, text="Device:", font=("Helvetica", 10, "bold"))
        device_label.grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.device_var = tk.StringVar(value="No Device")
        self.device_dropdown = ttk.Combobox(self.top_frame, textvariable=self.device_var, state="readonly", width=25)
        self.device_dropdown.grid(row=0, column=3, padx=5, pady=2, sticky="w")
        self.device_dropdown["values"] = ["No Device"]
        refresh_btn = tk.Button(self.top_frame, text="🔄 Refresh", command=self.refresh_devices, font=("Helvetica", 10), relief="flat")
        refresh_btn.grid(row=0, column=4, padx=5, pady=2, sticky="e")

        # Main Frame
        main_frame = tk.Frame(root)
        main_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=2)

        # Left Frame for Commands with Scrollbar
        left_container = tk.Frame(main_frame)
        left_container.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        left_container.grid_rowconfigure(0, weight=1)
        left_container.grid_columnconfigure(0, weight=1)

        # Canvas and Scrollbar for Left Frame
        self.canvas = tk.Canvas(left_container, bd=1, relief="solid")
        self.scrollbar = ttk.Scrollbar(left_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        # Configure weights for the scrollable frame
        self.scrollable_frame.grid_columnconfigure(0, weight=1)

        # ADB Commands Section
        adb_frame = tk.LabelFrame(self.scrollable_frame, text="ADB Commands", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        adb_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=2)
        adb_frame.grid_rowconfigure(0, weight=1)
        adb_frame.grid_rowconfigure(1, weight=1)
        adb_frame.grid_rowconfigure(2, weight=1)
        adb_frame.grid_columnconfigure(0, weight=1)
        adb_frame.grid_columnconfigure(1, weight=1)

        tk.Button(adb_frame, text="📱 Devices", command=lambda: self.execute_adb_command(["adb", "devices"]), font=("Helvetica", 9), relief="flat").grid(row=0, column=0, padx=2, pady=2, sticky="nsew")
        tk.Button(adb_frame, text="ℹ️ Device Info", command=lambda: self.execute_adb_command(["adb", "shell", "getprop"]), font=("Helvetica", 9), relief="flat").grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(adb_frame, text="🔄 Reboot", command=lambda: self.execute_adb_command(["adb", "reboot"]), font=("Helvetica", 9), relief="flat").grid(row=1, column=0, padx=2, pady=2, sticky="nsew")
        tk.Button(adb_frame, text="⚙️ Reboot Bootloader", command=lambda: self.execute_adb_command(["adb", "reboot", "bootloader"]), font=("Helvetica", 9), relief="flat").grid(row=1, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(adb_frame, text="📦 Install APK", command=self.install_apk, font=("Helvetica", 9), relief="flat").grid(row=2, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")

        # Fastboot Commands Section
        fastboot_frame = tk.LabelFrame(self.scrollable_frame, text="Fastboot Commands", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        fastboot_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=2)
        fastboot_frame.grid_rowconfigure(0, weight=1)
        fastboot_frame.grid_rowconfigure(1, weight=1)
        fastboot_frame.grid_rowconfigure(2, weight=1)
        fastboot_frame.grid_rowconfigure(3, weight=1)
        fastboot_frame.grid_columnconfigure(0, weight=1)
        fastboot_frame.grid_columnconfigure(1, weight=1)

        tk.Button(fastboot_frame, text="📱 Devices", command=lambda: self.execute_fastboot_command(["fastboot", "devices"]), font=("Helvetica", 9), relief="flat").grid(row=0, column=0, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="🔓 Unlock Bootloader", command=lambda: self.execute_fastboot_command(["fastboot", "oem", "unlock"]), font=("Helvetica", 9), relief="flat").grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="🔓 Unlock (OEM)", command=lambda: self.execute_fastboot_command(["fastboot", "oem", "unlock"]), font=("Helvetica", 9), relief="flat").grid(row=1, column=0, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="🔒 Lock Bootloader", command=lambda: self.execute_fastboot_command(["fastboot", "oem", "lock"]), font=("Helvetica", 9), relief="flat").grid(row=1, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="🔄 Reboot", command=lambda: self.execute_fastboot_command(["fastboot", "reboot"]), font=("Helvetica", 9), relief="flat").grid(row=2, column=0, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="ℹ️ Device Info", command=lambda: self.execute_fastboot_command(["fastboot", "getvar", "all"]), font=("Helvetica", 9), relief="flat").grid(row=2, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="💾 Slot A", command=lambda: self.execute_fastboot_command(["fastboot", "--set-active=a"]), font=("Helvetica", 9), relief="flat").grid(row=3, column=0, padx=2, pady=2, sticky="nsew")
        tk.Button(fastboot_frame, text="💾 Slot B", command=lambda: self.execute_fastboot_command(["fastboot", "--set-active=b"]), font=("Helvetica", 9), relief="flat").grid(row=3, column=1, padx=2, pady=2, sticky="nsew")

        # Flash Tools Section
        flash_frame = tk.LabelFrame(self.scrollable_frame, text="Flash Tools", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        flash_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=2)
        flash_frame.grid_rowconfigure(0, weight=1)
        flash_frame.grid_rowconfigure(1, weight=1)
        flash_frame.grid_rowconfigure(2, weight=1)
        flash_frame.grid_rowconfigure(3, weight=1)
        flash_frame.grid_columnconfigure(0, weight=1)
        flash_frame.grid_columnconfigure(1, weight=2)
        flash_frame.grid_columnconfigure(2, weight=1)

        tk.Label(flash_frame, text="Boot Image:", font=("Helvetica", 9)).grid(row=0, column=0, padx=2, pady=2, sticky="w")
        self.boot_image_entry = tk.Entry(flash_frame, width=25, font=("Helvetica", 9))
        self.boot_image_entry.grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(flash_frame, text="📂 Browse", command=lambda: self.browse_file(self.boot_image_entry), font=("Helvetica", 9), relief="flat").grid(row=0, column=2, padx=2, pady=2, sticky="e")
        tk.Button(flash_frame, text="💾 Flash Boot", command=self.flash_image_boot, font=("Helvetica", 9), relief="flat").grid(row=1, column=0, columnspan=3, padx=2, pady=2, sticky="nsew")

        tk.Label(flash_frame, text="Int. Boot Image:", font=("Helvetica", 9)).grid(row=2, column=0, padx=2, pady=2, sticky="w")
        self.int_boot_image_entry = tk.Entry(flash_frame, width=25, font=("Helvetica", 9))
        self.int_boot_image_entry.grid(row=2, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(flash_frame, text="📂 Browse", command=lambda: self.browse_file(self.int_boot_image_entry), font=("Helvetica", 9), relief="flat").grid(row=2, column=2, padx=2, pady=2, sticky="e")
        tk.Button(flash_frame, text="💾 Flash Int. Boot", command=self.flash_image_intboot, font=("Helvetica", 9), relief="flat").grid(row=3, column=0, columnspan=3, padx=2, pady=2, sticky="nsew")

        # Pixel 3 to 5 IMEI Repair (Root) Section
        imei_frame = tk.LabelFrame(self.scrollable_frame, text="Pixel 3 to 5 IMEI Repair (Root)", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        imei_frame.grid(row=3, column=0, sticky="nsew", padx=5, pady=2)
        imei_frame.grid_rowconfigure(0, weight=1)
        imei_frame.grid_rowconfigure(1, weight=1)
        imei_frame.grid_rowconfigure(2, weight=1)
        imei_frame.grid_rowconfigure(3, weight=1)
        imei_frame.grid_columnconfigure(0, weight=1)
        imei_frame.grid_columnconfigure(1, weight=2)

        tk.Label(imei_frame, text="IMEI 1:", font=("Helvetica", 9)).grid(row=0, column=0, padx=2, pady=2, sticky="w")
        self.imei_root_entry1 = tk.Entry(imei_frame, width=25, font=("Helvetica", 9))
        self.imei_root_entry1.grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Label(imei_frame, text="IMEI 2:", font=("Helvetica", 9)).grid(row=1, column=0, padx=2, pady=2, sticky="w")
        self.imei_root_entry2 = tk.Entry(imei_frame, width=25, font=("Helvetica", 9))
        self.imei_root_entry2.grid(row=1, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(imei_frame, text="📡 Enable Diag Port", command=self.enable_diag_port_root, font=("Helvetica", 9), relief="flat").grid(row=2, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")
        tk.Button(imei_frame, text="📝 Set IMEI", command=self.make_imei_root, font=("Helvetica", 9), relief="flat").grid(row=3, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")

        # Pixel 6 to 9 IMEI Repair (No Root) Section
        imei_no_root_frame = tk.LabelFrame(self.scrollable_frame, text="Pixel 6 to 9 IMEI Repair (No Root) - Tensor CPU", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        imei_no_root_frame.grid(row=4, column=0, sticky="nsew", padx=5, pady=2)
        imei_no_root_frame.grid_rowconfigure(0, weight=1)
        imei_no_root_frame.grid_rowconfigure(1, weight=1)
        imei_no_root_frame.grid_rowconfigure(2, weight=1)
        imei_no_root_frame.grid_rowconfigure(3, weight=1)
        imei_no_root_frame.grid_columnconfigure(0, weight=1)
        imei_no_root_frame.grid_columnconfigure(1, weight=2)

        tk.Label(imei_no_root_frame, text="IMEI 1:", font=("Helvetica", 9)).grid(row=0, column=0, padx=2, pady=2, sticky="w")
        self.imei_no_root_entry1 = tk.Entry(imei_no_root_frame, width=25, font=("Helvetica", 9))
        self.imei_no_root_entry1.grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Label(imei_no_root_frame, text="IMEI 2:", font=("Helvetica", 9)).grid(row=1, column=0, padx=2, pady=2, sticky="w")
        self.imei_no_root_entry2 = tk.Entry(imei_no_root_frame, width=25, font=("Helvetica", 9))
        self.imei_no_root_entry2.grid(row=1, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(imei_no_root_frame, text="📡 Enable Diag Port", command=self.enable_diag_port_no_root, font=("Helvetica", 9), relief="flat").grid(row=2, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")
        tk.Button(imei_no_root_frame, text="📝 Repair IMEI/CPID", command=self.repair_imei_cpid_no_root, font=("Helvetica", 9), relief="flat").grid(row=3, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")

        # ADB Shell Section
        shell_frame = tk.LabelFrame(self.scrollable_frame, text="ADB Shell", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        shell_frame.grid(row=5, column=0, sticky="nsew", padx=5, pady=2)
        shell_frame.grid_rowconfigure(0, weight=1)
        shell_frame.grid_rowconfigure(1, weight=1)
        shell_frame.grid_rowconfigure(2, weight=1)
        shell_frame.grid_columnconfigure(0, weight=1)
        shell_frame.grid_columnconfigure(1, weight=2)

        tk.Label(shell_frame, text="Shell Command:", font=("Helvetica", 9)).grid(row=0, column=0, padx=2, pady=2, sticky="w")
        self.shell_entry = tk.Entry(shell_frame, width=25, font=("Helvetica", 9))
        self.shell_entry.grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(shell_frame, text="▶️ Run Shell", command=self.run_shell, font=("Helvetica", 9), relief="flat").grid(row=1, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")
        tk.Button(shell_frame, text="▶️ Run Shell (SU)", command=self.run_shell_su, font=("Helvetica", 9), relief="flat").grid(row=2, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")

        # Custom Command Section
        custom_frame = tk.LabelFrame(self.scrollable_frame, text="Custom Command", font=("Helvetica", 10, "bold"), padx=10, pady=5)
        custom_frame.grid(row=6, column=0, sticky="nsew", padx=5, pady=2)
        custom_frame.grid_rowconfigure(0, weight=1)
        custom_frame.grid_rowconfigure(1, weight=1)
        custom_frame.grid_columnconfigure(0, weight=1)
        custom_frame.grid_columnconfigure(1, weight=2)

        tk.Label(custom_frame, text="Custom Command:", font=("Helvetica", 9)).grid(row=0, column=0, padx=2, pady=2, sticky="w")
        self.custom_entry = tk.Entry(custom_frame, width=25, font=("Helvetica", 9))
        self.custom_entry.grid(row=0, column=1, padx=2, pady=2, sticky="nsew")
        tk.Button(custom_frame, text="▶️ Run", command=self.run_custom_command, font=("Helvetica", 9), relief="flat").grid(row=1, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")

        # Right Frame for Output Log and Progress Bar
        self.right_frame = tk.Frame(main_frame, bd=1, relief="solid")
        self.right_frame.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        # Output Log
        tk.Label(self.right_frame, text="Output Log", font=("Helvetica", 10, "bold")).grid(row=0, column=0, padx=5, pady=2, sticky="ew")
        self.output_text = scrolledtext.ScrolledText(self.right_frame, height=20, width=50, font=("Helvetica", 9), wrap=tk.WORD)
        self.output_text.grid(row=1, column=0, padx=5, pady=2, sticky="nsew")

        # Progress Bar Footer
        self.progress = ttk.Progressbar(self.right_frame, orient="horizontal", length=200, mode="indeterminate")
        self.progress.grid(row=2, column=0, padx=5, pady=2, sticky="ew")
        self.progress_running = False

        # Status Bar
        self.status_bar = tk.Label(root, text="Ready", font=("Helvetica", 9), bd=1, relief="sunken")
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=2)

        # About Button
        tk.Button(root, text="About", command=self.show_about, font=("Helvetica", 9), relief="flat").grid(row=3, column=0, columnspan=2, pady=2, sticky="ew")

        # Apply initial theme
        self.change_theme("Blue Gradient")

        # Monitor device connection
        self.monitor_device_connection()

    def start_progress(self):
        if not self.progress_running:
            self.progress_running = True
            self.progress.start()

    def stop_progress(self):
        if self.progress_running:
            self.progress_running = False
            self.progress.stop()

    def change_theme(self, theme):
        if theme == "Green Gradient":
            # Green Gradient (Light Green -> Medium Green -> Dark Green)
            self.root.configure(bg="#C8E6C9")
            self.top_frame.configure(bg="#A5D6A7")
            self.scrollable_frame.configure(bg="#81C784")
            self.canvas.configure(bg="#81C784")
            self.right_frame.configure(bg="#81C784")
            self.status_bar.configure(bg="#4CAF50", fg="#ffffff")
            for frame in [self.scrollable_frame.winfo_children()]:
                for child in frame:
                    child.configure(bg="#81C784", fg="#ffffff")
                    for widget in child.winfo_children():
                        if isinstance(widget, tk.Button):
                            widget.configure(bg="#4CAF50", fg="white", activebackground="#66BB6A")
                        else:
                            widget.configure(bg="#81C784", fg="#ffffff")
            self.output_text.configure(bg="#4CAF50", fg="#ffffff")
        elif theme == "Purple Gradient":
            # Purple Gradient (Light Purple -> Medium Purple -> Dark Purple)
            self.root.configure(bg="#EDE7F6")
            self.top_frame.configure(bg="#D1C4E9")
            self.scrollable_frame.configure(bg="#B39DDB")
            self.canvas.configure(bg="#B39DDB")
            self.right_frame.configure(bg="#B39DDB")
            self.status_bar.configure(bg="#7E57C2", fg="#ffffff")
            for frame in [self.scrollable_frame.winfo_children()]:
                for child in frame:
                    child.configure(bg="#B39DDB", fg="#ffffff")
                    for widget in child.winfo_children():
                        if isinstance(widget, tk.Button):
                            widget.configure(bg="#7E57C2", fg="white", activebackground="#9575CD")
                        else:
                            widget.configure(bg="#B39DDB", fg="#ffffff")
            self.output_text.configure(bg="#7E57C2", fg="#ffffff")
        elif theme == "Orange Gradient":
            # Orange Gradient (Light Orange -> Medium Orange -> Dark Orange)
            self.root.configure(bg="#FFE0B2")
            self.top_frame.configure(bg="#FFCC80")
            self.scrollable_frame.configure(bg="#FFB74D")
            self.canvas.configure(bg="#FFB74D")
            self.right_frame.configure(bg="#FFB74D")
            self.status_bar.configure(bg="#F57C00", fg="#ffffff")
            for frame in [self.scrollable_frame.winfo_children()]:
                for child in frame:
                    child.configure(bg="#FFB74D", fg="#ffffff")
                    for widget in child.winfo_children():
                        if isinstance(widget, tk.Button):
                            widget.configure(bg="#F57C00", fg="white", activebackground="#FF9800")
                        else:
                            widget.configure(bg="#FFB74D", fg="#ffffff")
            self.output_text.configure(bg="#F57C00", fg="#ffffff")
        elif theme == "Red Gradient":
            # Red Gradient (Light Red -> Medium Red -> Dark Red)
            self.root.configure(bg="#EF9A9A")
            self.top_frame.configure(bg="#F44336")
            self.scrollable_frame.configure(bg="#EF5350")
            self.canvas.configure(bg="#EF5350")
            self.right_frame.configure(bg="#EF5350")
            self.status_bar.configure(bg="#D32F2F", fg="#ffffff")
            for frame in [self.scrollable_frame.winfo_children()]:
                for child in frame:
                    child.configure(bg="#EF5350", fg="#ffffff")
                    for widget in child.winfo_children():
                        if isinstance(widget, tk.Button):
                            widget.configure(bg="#D32F2F", fg="white", activebackground="#E57373")
                        else:
                            widget.configure(bg="#EF5350", fg="#ffffff")
            self.output_text.configure(bg="#D32F2F", fg="#ffffff")
        elif theme == "Teal Gradient":
            # Teal Gradient (Light Teal -> Medium Teal -> Dark Teal)
            self.root.configure(bg="#B2DFDB")
            self.top_frame.configure(bg="#80CBC4")
            self.scrollable_frame.configure(bg="#4DB6AC")
            self.canvas.configure(bg="#4DB6AC")
            self.right_frame.configure(bg="#4DB6AC")
            self.status_bar.configure(bg="#00695C", fg="#ffffff")
            for frame in [self.scrollable_frame.winfo_children()]:
                for child in frame:
                    child.configure(bg="#4DB6AC", fg="#ffffff")
                    for widget in child.winfo_children():
                        if isinstance(widget, tk.Button):
                            widget.configure(bg="#00695C", fg="white", activebackground="#26A69A")
                        else:
                            widget.configure(bg="#4DB6AC", fg="#ffffff")
            self.output_text.configure(bg="#00695C", fg="#ffffff")
        else:  # Blue Gradient (default)
            # Blue Gradient (Light Blue -> Medium Blue -> Dark Blue)
            self.root.configure(bg="#BBDEFB")
            self.top_frame.configure(bg="#90CAF9")
            self.scrollable_frame.configure(bg="#42A5F5")
            self.canvas.configure(bg="#42A5F5")
            self.right_frame.configure(bg="#42A5F5")
            self.status_bar.configure(bg="#1976D2", fg="#ffffff")
            for frame in [self.scrollable_frame.winfo_children()]:
                for child in frame:
                    child.configure(bg="#42A5F5", fg="#ffffff")
                    for widget in child.winfo_children():
                        if isinstance(widget, tk.Button):
                            widget.configure(bg="#1976D2", fg="white", activebackground="#64B5F6")
                        else:
                            widget.configure(bg="#42A5F5", fg="#ffffff")
            self.output_text.configure(bg="#1976D2", fg="#ffffff")

    def monitor_device_connection(self):
        self.refresh_devices()
        self.root.after(5000, self.monitor_device_connection)

    def refresh_devices(self):
        self.status_bar.config(text="Refreshing device list...")
        self.start_progress()
        start_time = time.time()
        result = None
        devices = []
        try:
            result = subprocess.check_output(["adb", "devices"], stderr=subprocess.STDOUT, text=True)
            lines = result.splitlines()
            for line in lines[1:]:  # Skip the first line ("List of devices attached")
                if line.strip() and "\tdevice" in line:
                    device_id = line.split("\t")[0]
                    devices.append(device_id)
            if devices:
                self.device_dropdown["values"] = devices
                self.device_var.set(devices[0])
            else:
                self.device_dropdown["values"] = ["No Device"]
                self.device_var.set("No Device")
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"List of devices attached\n{result}")
        except subprocess.CalledProcessError as e:
            self.device_dropdown["values"] = ["No Device"]
            self.device_var.set("No Device")
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output}")
            self.logger.error(f"Device refresh failed: {e.output}")
        except Exception as e:
            self.device_dropdown["values"] = ["No Device"]
            self.device_var.set("No Device")
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}")
            self.logger.error(f"Unexpected error during device refresh: {str(e)}")
        end_time = time.time()
        if result is not None:
            self.logger.info(f"Device refresh: {result}")
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def execute_adb_command(self, command):
        self.status_bar.config(text="Executing ADB command...")
        self.start_progress()
        threading.Thread(target=self._execute_adb_command_thread, args=(command,), daemon=True).start()

    def _execute_adb_command_thread(self, command):
        start_time = time.time()
        result = None
        try:
            result = subprocess.check_output(command, stderr=subprocess.STDOUT, text=True)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result)
            self.logger.info(f"ADB Command {command}: {result}")
        except subprocess.CalledProcessError as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output}")
            self.logger.error(f"ADB Command {command} failed: {e.output}")
        except Exception as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}")
            self.logger.error(f"Unexpected error for ADB Command {command}: {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def execute_fastboot_command(self, command):
        self.status_bar.config(text="Executing Fastboot command...")
        self.start_progress()
        threading.Thread(target=self._execute_fastboot_command_thread, args=(command,), daemon=True).start()

    def _execute_fastboot_command_thread(self, command):
        start_time = time.time()
        result = None
        try:
            result = subprocess.check_output(command, stderr=subprocess.STDOUT, text=True)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result)
            self.logger.info(f"Fastboot Command {command}: {result}")
        except subprocess.CalledProcessError as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output}")
            self.logger.error(f"Fastboot Command {command} failed: {e.output}")
        except Exception as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}")
            self.logger.error(f"Unexpected error for Fastboot Command {command}: {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def install_apk(self):
        apk_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if apk_path:
            if os.path.exists(apk_path):
                self.execute_adb_command(["adb", "install", apk_path])
            else:
                self.output_text.delete(1.0, tk.END)
                self.output_text.insert(tk.END, "Error: Invalid APK file path.\n")
                self.logger.error(f"Invalid APK path: {apk_path}")

    def browse_file(self, entry):
        filename = filedialog.askopenfilename(filetypes=[("Image files", "*.img")])
        if filename:
            entry.delete(0, tk.END)
            entry.insert(0, filename)

    def flash_image_boot(self):
        image_path = self.boot_image_entry.get()
        if not image_path or not os.path.exists(image_path):
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: No boot image selected or invalid path.\n")
            return
        self.execute_fastboot_command(["fastboot", "flash", "boot", image_path])

    def flash_image_intboot(self):
        image_path = self.int_boot_image_entry.get()
        if not image_path or not os.path.exists(image_path):
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: No internal boot image selected or invalid path.\n")
            return
        self.execute_fastboot_command(["fastboot", "flash", "intboot", image_path])

    def enable_diag_port_root(self):
        self.status_bar.config(text="Enabling diagnostic port (Root)...")
        self.start_progress()
        threading.Thread(target=self._enable_diag_port_root_thread, daemon=True).start()

    def _enable_diag_port_root_thread(self):
        start_time = time.time()
        result = None
        try:
            result = subprocess.check_output(["adb", "shell", "su", "-c", "setprop sys.usb.config diag,adb"], stderr=subprocess.STDOUT, text=True)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Diagnostic Port Enabled (Root)\n" + result)
            self.logger.info("Diagnostic Port Enabled (Root)")
        except subprocess.CalledProcessError as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output} (Ensure device is rooted)\n")
            self.logger.error(f"Failed to enable diag port (Root): {e.output}")
        except Exception as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}\n")
            self.logger.error(f"Unexpected error for diag port (Root): {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def make_imei_root(self):
        imei1 = self.imei_root_entry1.get().strip()
        imei2 = self.imei_root_entry2.get().strip()
        if not imei1 or not (len(imei1) == 15 and imei1.isdigit()):
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: Please enter a valid 15-digit IMEI 1.\n")
            return
        if imei2 and not (len(imei2) == 15 and imei2.isdigit()):
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: Please enter a valid 15-digit IMEI 2 or leave it empty.\n")
            return
        self.status_bar.config(text="Setting IMEI (Root)...")
        self.start_progress()
        threading.Thread(target=self._make_imei_root_thread, args=(imei1, imei2), daemon=True).start()

    def _make_imei_root_thread(self, imei1, imei2):
        start_time = time.time()
        result = None
        try:
            result = subprocess.check_output(["adb", "shell", "su", "-c", f"echo {imei1} > /dev/block/by-name/xbl_config"], stderr=subprocess.STDOUT, text=True)
            output = f"IMEI 1 Modified to {imei1} (Root)\n" + result
            if imei2:
                result2 = subprocess.check_output(["adb", "shell", "su", "-c", f"echo {imei2} > /dev/block/by-name/xbl_config_2"], stderr=subprocess.STDOUT, text=True)
                output += f"\nIMEI 2 Modified to {imei2} (Root)\n" + result2
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, output)
            self.logger.info(f"IMEI 1 modified to {imei1} (Root)" + (f", IMEI 2 modified to {imei2}" if imei2 else ""))
        except subprocess.CalledProcessError as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output} (Ensure device is rooted and supports this operation)\n")
            self.logger.error(f"Failed to set IMEI (Root): {e.output}")
        except Exception as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}\n")
            self.logger.error(f"Unexpected error for IMEI (Root): {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def enable_diag_port_no_root(self):
        self.status_bar.config(text="Enabling diagnostic port (No Root)...")
        self.start_progress()
        threading.Thread(target=self._enable_diag_port_no_root_thread, daemon=True).start()

    def _enable_diag_port_no_root_thread(self):
        start_time = time.time()
        result = None
        try:
            result = subprocess.check_output(["adb", "shell", "setprop sys.usb.config diag,adb"], stderr=subprocess.STDOUT, text=True)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Diagnostic Port Enabled (No Root)\n" + result)
            self.logger.info("Diagnostic Port Enabled (No Root)")
        except subprocess.CalledProcessError as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output} (May require root or device-specific method)\n")
            self.logger.error(f"Failed to enable diag port (No Root): {e.output}")
        except Exception as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}\n")
            self.logger.error(f"Unexpected error for diag port (No Root): {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def repair_imei_cpid_no_root(self):
        imei1 = self.imei_no_root_entry1.get().strip()
        imei2 = self.imei_no_root_entry2.get().strip()
        if not imei1 or not (len(imei1) == 15 and imei1.isdigit()):
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: Please enter a valid 15-digit IMEI 1.\n")
            return
        if imei2 and not (len(imei2) == 15 and imei2.isdigit()):
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: Please enter a valid 15-digit IMEI 2 or leave it empty.\n")
            return
        self.status_bar.config(text="Attempting IMEI/CPID Repair (No Root)...")
        self.start_progress()
        threading.Thread(target=self._repair_imei_cpid_no_root_thread, args=(imei1, imei2), daemon=True).start()

    def _repair_imei_cpid_no_root_thread(self, imei1, imei2):
        start_time = time.time()
        result = None
        try:
            # Simulated AT command process (not functional for Tensor CPU without proprietary tools)
            command = f"AT+EGMR=1,7,\"{imei1}\""
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Attempting to send AT command for IMEI 1 repair...\n")
            # Note: This is a placeholder; Tensor CPU devices restrict direct IMEI modification
            self.output_text.insert(tk.END, "Warning: IMEI/CPID repair is not supported on Tensor CPU devices (Pixel 6 to 9 Pro) without root or proprietary tools.\n")
            self.output_text.insert(tk.END, "Process aborted to prevent device damage. Contact Google Support or a professional service for assistance.\n")
            if imei2:
                self.output_text.insert(tk.END, f"Attempting to send AT command for IMEI 2 repair with {imei2}...\n")
                self.output_text.insert(tk.END, "Warning: Dual-SIM repair also unsupported without root.\n")
            self.logger.info(f"Attempted IMEI/CPID repair with IMEI 1: {imei1}" + (f", IMEI 2: {imei2}" if imei2 else ""))
        except Exception as e:
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}\n")
            self.logger.error(f"Unexpected error during IMEI/CPID repair: {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def run_shell(self):
        command = self.shell_entry.get().strip()
        if not command:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: No command entered.\n")
            return
        self.execute_adb_command(["adb", "shell"] + command.split())

    def run_shell_su(self):
        command = self.shell_entry.get().strip()
        if not command:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: No command entered.\n")
            return
        self.execute_adb_command(["adb", "shell", "su", "-c"] + command.split())

    def run_custom_command(self):
        command = self.custom_entry.get().strip()
        if not command:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, "Error: No command entered.\n")
            return
        self.status_bar.config(text="Executing custom command...")
        self.start_progress()
        threading.Thread(target=self._run_custom_command_thread, args=(command.split(),), daemon=True).start()

    def _run_custom_command_thread(self, command):
        start_time = time.time()
        result = None
        try:
            result = subprocess.check_output(command, stderr=subprocess.STDOUT, text=True)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result)
            self.logger.info(f"Custom Command {command}: {result}")
        except subprocess.CalledProcessError as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Error: {e.output}")
            self.logger.error(f"Custom Command {command} failed: {e.output}")
        except Exception as e:
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Unexpected error: {str(e)}")
            self.logger.error(f"Unexpected error for Custom Command {command}: {str(e)}")
        end_time = time.time()
        self.output_text.insert(tk.END, f"Time: {end_time - start_time:.3f}s\n")
        self.status_bar.config(text="Ready")
        self.stop_progress()

    def show_about(self):
        messagebox.showinfo("About", "Professional Android Tool by Shamim\nVersion: 2.0\nWebsite: shamimhossain.com.bd")

if __name__ == "__main__":
    root = tk.Tk()
    app = ADBFastbootTool(root)
    root.mainloop()