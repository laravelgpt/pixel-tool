import customtkinter as ctk
from tkinter import messagebox, filedialog, ttk
import subprocess
import os
import time
import logging
import threading
import re
import sys
import platform
import requests
import zipfile
import shutil
from datetime import datetime

class ADBFastbootTool:
    def __init__(self, root):
        self.root = root
        self.root.title("SHAMIM - Professional Android Tool v2.9")
        self.root.geometry("1200x800")
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=7)  # 70% left
        self.root.grid_columnconfigure(1, weight=3)  # 30% right

        # Appearance setup
        ctk.set_appearance_mode("dark")
        self.color_theme = ctk.StringVar(value="green")
        ctk.set_default_color_theme(self.color_theme.get())

        # Logging setup
        logging.basicConfig(filename="android_tool.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
        self.logger = logging.getLogger()

        # Top Frame
        self.top_frame = ctk.CTkFrame(root, fg_color="#2a2d2e")
        self.top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=5)
        self.top_frame.grid_columnconfigure(2, weight=1)

        theme_label = ctk.CTkLabel(self.top_frame, text="Theme:", font=("Helvetica", 12, "bold"), text_color="white")
        theme_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        theme_options = ["green", "blue", "orange"]
        self.theme_menu = ctk.CTkOptionMenu(self.top_frame, variable=self.color_theme, values=theme_options, command=self.change_theme)
        self.theme_menu.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        device_label = ctk.CTkLabel(self.top_frame, text="Device:", font=("Helvetica", 12, "bold"), text_color="white")
        device_label.grid(row=0, column=2, padx=10, pady=5, sticky="w")
        self.device_var = ctk.StringVar(value="No Device")
        self.device_dropdown = ctk.CTkComboBox(self.top_frame, variable=self.device_var, state="readonly", width=250)
        self.device_dropdown.grid(row=0, column=3, padx=10, pady=5, sticky="w")
        self.device_dropdown.set("No Device")
        refresh_btn = ctk.CTkButton(self.top_frame, text="🔄 Refresh", command=self.refresh_devices, fg_color="#2a9d8f", hover_color="#218c81")
        refresh_btn.grid(row=0, column=4, padx=10, pady=5, sticky="e")

        # Main Frame
        main_frame = ctk.CTkFrame(root)
        main_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=7)
        main_frame.grid_columnconfigure(1, weight=3)

        # Left Frame (70%)
        self.left_frame = ctk.CTkFrame(main_frame)
        self.left_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.left_frame.grid_rowconfigure(0, weight=1)
        self.left_frame.grid_columnconfigure(0, weight=1)

        # Tab Menu
        self.notebook = ctk.CTkTabview(self.left_frame)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.notebook.add("ADB")
        self.notebook.add("Fastboot")
        self.notebook.add("Recovery")
        self.adb_tab = self.notebook.tab("ADB")
        self.fastboot_tab = self.notebook.tab("Fastboot")
        self.recovery_tab = self.notebook.tab("Recovery")

        # Right Frame (30%)
        self.right_frame = ctk.CTkFrame(main_frame, fg_color="#1a1d1e")
        self.right_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.right_frame, text="Output Log", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        self.output_text = ctk.CTkTextbox(self.right_frame, height=400, width=300, font=("Helvetica", 10), fg_color="#2a2d2e", text_color="white")
        self.output_text.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        self.output_text.tag_config("success", foreground="#00FF00")
        self.output_text.tag_config("error", foreground="#FF0000")
        self.output_text.tag_config("warning", foreground="#FFFF00")
        self.output_text.tag_config("info", foreground="#FFFFFF")

        # Progress Bar with Speed
        self.progress_frame = ctk.CTkFrame(self.right_frame)
        self.progress_frame.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        self.progress_frame.grid_columnconfigure(1, weight=1)
        self.speed_label = ctk.CTkLabel(self.progress_frame, text="Speed: 0 MB/s", font=("Helvetica", 10), text_color="white")
        self.speed_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.progress = ctk.CTkProgressBar(self.progress_frame, mode="determinate")
        self.progress.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.progress.set(0)
        self.progress_label = ctk.CTkLabel(self.progress_frame, text="0%", font=("Helvetica", 10), text_color="white")
        self.progress_label.grid(row=0, column=2, padx=5, pady=5)
        self.progress_running = False

        # Status Bar
        self.status_bar = ctk.CTkLabel(root, text="Ready", font=("Helvetica", 10), fg_color="#2a9d8f", text_color="white")
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

        # Bottom Frame with About and Help Buttons
        self.bottom_frame = ctk.CTkFrame(root, fg_color="#2a2d2e")
        self.bottom_frame.grid(row=3, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        self.bottom_frame.grid_columnconfigure(0, weight=1)
        self.bottom_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkButton(self.bottom_frame, text="About", command=self.show_about, fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        ctk.CTkButton(self.bottom_frame, text="Help", command=self.show_help, fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Setup tabs
        self.setup_adb_tab()
        self.setup_fastboot_tab()
        self.setup_recovery_tab()

        self.change_theme(self.color_theme.get())
        self.root.after(0, self.check_and_install_adb_fastboot)

    def change_theme(self, theme):
        ctk.set_default_color_theme(theme)
        self.theme_menu.set(theme)
        self.root.update()

    def check_and_install_adb_fastboot(self):
        try:
            adb_version = self.execute_subprocess(["adb", "--version"])
            self.update_output(f"ADB Version: {adb_version}\n", "info")
            self.logger.info("ADB detected successfully")
        except Exception as e:
            self.update_output("ADB not found. Attempting installation...\n", "warning")
            self.logger.warning("ADB not found, prompting for installation")
            if messagebox.askyesno("ADB Not Found", "ADB is missing. Install automatically?"):
                self.install_adb_automatically()
            else:
                sys.exit(1)

    def install_adb_automatically(self):
        self.status_bar.configure(text="Installing ADB/Fastboot...")
        self.start_progress()
        try:
            os_name = platform.system().lower()
            url = f"https://dl.google.com/android/repository/platform-tools-latest-{os_name}.zip"
            extract_dir = os.path.join(os.path.expanduser("~"), "AppData" if os_name == "windows" else "Library" if os_name == "darwin" else "Android", "platform-tools")
            os.makedirs(extract_dir, exist_ok=True)
            zip_path = os.path.join(extract_dir, "platform-tools.zip")
            response = requests.get(url, stream=True)
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            start_time = time.time()
            with open(zip_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        elapsed = time.time() - start_time
                        speed = downloaded / (elapsed * 1024 * 1024) if elapsed > 0 else 0
                        self.update_progress(downloaded / total_size, speed)
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(extract_dir)
            os.remove(zip_path)
            os.environ["PATH"] += os.pathsep + extract_dir
            self.update_output(f"Installed to {extract_dir}\n", "success")
            self.logger.info(f"ADB/Fastboot installed to {extract_dir}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
            self.logger.error(f"ADB installation failed: {str(e)}")
        finally:
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def setup_adb_tab(self):
        adb_main_frame = ctk.CTkFrame(self.adb_tab)
        adb_main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        for i in range(4):
            adb_main_frame.grid_rowconfigure(i, weight=1)
        adb_main_frame.grid_columnconfigure(0, weight=1)
        adb_main_frame.grid_columnconfigure(1, weight=1)

        # Device Operations
        device_ops_frame = ctk.CTkFrame(adb_main_frame)
        device_ops_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        device_ops_frame.grid_columnconfigure(0, weight=1)
        device_ops_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(device_ops_frame, text="Device Operations", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(device_ops_frame, text="ℹ️ Info", command=lambda: self.execute_adb_command(["adb", "shell", "getprop"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(device_ops_frame, text="🔄 Reboot", command=lambda: self.execute_adb_command(["adb", "reboot"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # APK Installation
        apk_frame = ctk.CTkFrame(adb_main_frame)
        apk_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        apk_frame.grid_columnconfigure(0, weight=1)
        apk_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(apk_frame, text="APK Installation", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(apk_frame, text="📦 Install", command=self.install_apk, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(apk_frame, text="📥 Sideload", command=self.sideload_apk, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # IMEI Repair (Root)
        imei_root_frame = ctk.CTkFrame(adb_main_frame)
        imei_root_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        imei_root_frame.grid_columnconfigure(0, weight=2)
        imei_root_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(imei_root_frame, text="IMEI Repair (Root)", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        vcmd = (self.root.register(self.validate_imei), '%P')
        self.imei_root_entry1 = ctk.CTkEntry(imei_root_frame, width=200, placeholder_text="IMEI 1 (15 digits)", validate="key", validatecommand=vcmd)
        self.imei_root_entry1.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        self.imei_root_entry2 = ctk.CTkEntry(imei_root_frame, width=200, placeholder_text="IMEI 2 (optional)", validate="key", validatecommand=vcmd)
        self.imei_root_entry2.grid(row=2, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(imei_root_frame, text="📝 Set", command=self.confirm_make_imei_root, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # IMEI Repair (No Root)
        imei_no_root_frame = ctk.CTkFrame(adb_main_frame)
        imei_no_root_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        imei_no_root_frame.grid_columnconfigure(0, weight=2)
        imei_no_root_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(imei_no_root_frame, text="IMEI Repair (No Root)", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        self.imei_no_root_entry1 = ctk.CTkEntry(imei_no_root_frame, width=200, placeholder_text="IMEI 1 (15 digits)", validate="key", validatecommand=vcmd)
        self.imei_no_root_entry1.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        self.imei_no_root_entry2 = ctk.CTkEntry(imei_no_root_frame, width=200, placeholder_text="IMEI 2 (optional)", validate="key", validatecommand=vcmd)
        self.imei_no_root_entry2.grid(row=2, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(imei_no_root_frame, text="📝 Repair", command=self.confirm_repair_imei_cpid_no_root, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # SIM Network Bypass
        sim_bypass_frame = ctk.CTkFrame(adb_main_frame)
        sim_bypass_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)
        sim_bypass_frame.grid_columnconfigure(0, weight=1)
        sim_bypass_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(sim_bypass_frame, text="SIM Network Bypass", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(sim_bypass_frame, text="📱 Check", command=self.check_sim_bypass_compatibility, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(sim_bypass_frame, text="🔓 Unlock", command=self.confirm_sim_network_bypass, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # OTA Update Control
        ota_frame = ctk.CTkFrame(adb_main_frame)
        ota_frame.grid(row=2, column=1, sticky="nsew", padx=5, pady=5)
        ota_frame.grid_columnconfigure(0, weight=1)
        ota_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(ota_frame, text="OTA Update Control", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(ota_frame, text="🚫 Disable", command=self.confirm_disable_ota_update, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(ota_frame, text="✅ Enable", command=self.confirm_enable_ota_update, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Samsung KG Unlock
        kg_frame = ctk.CTkFrame(adb_main_frame)
        kg_frame.grid(row=3, column=0, sticky="nsew", padx=5, pady=5)
        kg_frame.grid_columnconfigure(0, weight=1)
        kg_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(kg_frame, text="Samsung KG Unlock", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(kg_frame, text="🔓 Unlock", command=self.confirm_kg_unlock, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(kg_frame, text="ℹ️ Status", command=self.check_kg_status, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Admin Lock/Demo
        admin_frame = ctk.CTkFrame(adb_main_frame)
        admin_frame.grid(row=3, column=1, sticky="nsew", padx=5, pady=5)
        admin_frame.grid_columnconfigure(0, weight=1)
        admin_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(admin_frame, text="Admin Lock/Demo", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(admin_frame, text="🔒 Enable", command=self.confirm_enable_admin_lock, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(admin_frame, text="🔓 Disable", command=self.confirm_disable_admin_lock, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

    def setup_fastboot_tab(self):
        fastboot_frame = ctk.CTkFrame(self.fastboot_tab)
        fastboot_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        fastboot_frame.grid_rowconfigure(0, weight=0)  # Buttons
        fastboot_frame.grid_rowconfigure(1, weight=0)  # File input frame
        fastboot_frame.grid_rowconfigure(2, weight=0)  # Text widget
        fastboot_frame.grid_rowconfigure(3, weight=1)  # Treeview
        fastboot_frame.grid_rowconfigure(4, weight=0)  # Flash button
        fastboot_frame.grid_columnconfigure(0, weight=1)

        # Row 0: Buttons in 2 Columns
        button_frame = ctk.CTkFrame(fastboot_frame)
        button_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(button_frame, text="Fastboot Operations", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(button_frame, text="🔓 Unlock BL", command=lambda: self.execute_fastboot_command(["fastboot", "oem", "unlock"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(button_frame, text="🔒 Lock BL", command=lambda: self.execute_fastboot_command(["fastboot", "oem", "lock"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(button_frame, text="🔄 Reboot", command=lambda: self.execute_fastboot_command(["fastboot", "reboot"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=2, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(button_frame, text="ℹ️ Info", command=lambda: self.execute_fastboot_command(["fastboot", "getvar", "all"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        # Row 1: File Input Frame
        file_frame = ctk.CTkFrame(fastboot_frame)
        file_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        file_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(file_frame, text="Flash File (.bat):", text_color="white").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.fastboot_flash_file_entry = ctk.CTkEntry(file_frame, width=250)
        self.fastboot_flash_file_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(file_frame, text="📂 Browse", command=self.browse_fastboot_bat_file, fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=2, padx=5, pady=5, sticky="e")

        # Row 2: Text Widget for .bat File Content
        self.bat_content_text = ctk.CTkTextbox(fastboot_frame, height=100, font=("Helvetica", 10), fg_color="#2a2d2e", text_color="white")
        self.bat_content_text.grid(row=2, column=0, padx=5, pady=5, sticky="ew")
        self.bat_content_text.insert("1.0", "Select a .bat file to view its contents here.")
        self.bat_content_text.configure(state="disabled")

        # Row 3: Treeview for Partitions
        self.fastboot_partition_table = ttk.Treeview(fastboot_frame, columns=("Select", "File Name", "Partition", "Size", "Path"), show="headings", height=10)
        self.fastboot_partition_table.grid(row=3, column=0, padx=5, pady=5, sticky="nsew")
        self.fastboot_partition_table.heading("Select", text="Select")
        self.fastboot_partition_table.heading("File Name", text="File Name")
        self.fastboot_partition_table.heading("Partition", text="Partition")
        self.fastboot_partition_table.heading("Size", text="Size (MB)")
        self.fastboot_partition_table.heading("Path", text="Full Path")
        self.fastboot_partition_table.column("Select", width=50)
        self.fastboot_partition_table.column("File Name", width=150)
        self.fastboot_partition_table.column("Partition", width=150)
        self.fastboot_partition_table.column("Size", width=100)
        self.fastboot_partition_table.column("Path", width=200)
        self.fastboot_partition_table.tag_configure("checked", background="#2a9d8f")
        self.fastboot_partition_table.tag_configure("unchecked", background="#2a2d2e")
        self.fastboot_partition_table.bind("<Button-1>", self.toggle_fastboot_partition)

        # Row 4: Flash Button
        ctk.CTkButton(fastboot_frame, text="💾 Flash Selected", command=self.flash_fastboot_selected_images, fg_color="#2a9d8f", hover_color="#218c81").grid(row=4, column=0, padx=5, pady=5, sticky="ew")

    def setup_recovery_tab(self):
        recovery_frame = ctk.CTkFrame(self.recovery_tab)
        recovery_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        recovery_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(recovery_frame, text="Recovery Operations", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(recovery_frame, text="🔄 Reboot Recovery", command=lambda: self.execute_adb_command(["adb", "reboot", "recovery"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(recovery_frame, text="ℹ️ Check Recovery", command=lambda: self.execute_adb_command(["adb", "shell", "recovery", "--check"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=2, column=0, padx=5, pady=5, sticky="ew")

    def validate_imei(self, value):
        if len(value) > 15:
            return False
        return value.isdigit() or value == ""

    def start_progress(self):
        self.progress_running = True
        self.progress.set(0)
        self.progress_label.configure(text="0%")
        self.speed_label.configure(text="Speed: 0 MB/s")

    def stop_progress(self):
        self.progress_running = False
        self.progress.set(1)
        self.progress_label.configure(text="100%")
        self.speed_label.configure(text="Speed: 0 MB/s")

    def update_progress(self, value, speed=0):
        if self.progress_running:
            self.progress.set(value)
            self.progress_label.configure(text=f"{int(value * 100)}%")
            self.speed_label.configure(text=f"Speed: {speed:.2f} MB/s")

    def execute_subprocess(self, command, retries=2, delay=1):
        for attempt in range(retries + 1):
            try:
                result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60)
                if result.returncode != 0:
                    raise subprocess.CalledProcessError(result.returncode, command, result.stdout, result.stderr)
                return result.stdout
            except Exception as e:
                if attempt == retries:
                    raise Exception(f"Command {command} failed after {retries} retries: {str(e)}")
                time.sleep(delay)
        return None

    def update_output(self, message, tag="info", append=False):
        if not append:
            self.output_text.delete("1.0", ctk.END)
        self.output_text.insert(ctk.END, message, tag)
        self.output_text.see(ctk.END)
        self.logger.info(message.strip())

    def execute_adb_command(self, command):
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Executing ADB...")
        self.start_progress()
        threading.Thread(target=self._execute_adb_command_thread, args=(command,), daemon=True).start()

    def _execute_adb_command_thread(self, command):
        start_time = time.time()
        try:
            result = self.execute_subprocess(command)
            self.update_output(f"Command: {' '.join(command)}\nResult: {result}\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def execute_fastboot_command(self, command):
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Executing Fastboot...")
        self.start_progress()
        threading.Thread(target=self._execute_fastboot_command_thread, args=(command,), daemon=True).start()

    def _execute_fastboot_command_thread(self, command):
        start_time = time.time()
        try:
            result = self.execute_subprocess(command)
            self.update_output(f"Command: {' '.join(command)}\nResult: {result}\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def install_apk(self):
        apk_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if apk_path and os.path.exists(apk_path):
            self.execute_adb_command(["adb", "install", "-r", apk_path])
        else:
            self.update_output("Invalid APK path.\n", "error")

    def sideload_apk(self):
        apk_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if apk_path and os.path.exists(apk_path):
            self.execute_adb_command(["adb", "sideload", apk_path])
        else:
            self.update_output("Invalid APK path.\n", "error")

    def browse_fastboot_bat_file(self):
        """Browse a .bat file, display its contents in text widget, and parse for Treeview."""
        filename = filedialog.askopenfilename(filetypes=[("BAT files", "*.bat")])
        if filename:
            self.fastboot_flash_file_entry.delete(0, ctk.END)
            self.fastboot_flash_file_entry.insert(0, filename)
            # Display .bat file content in text widget
            self.bat_content_text.configure(state="normal")
            self.bat_content_text.delete("1.0", ctk.END)
            try:
                with open(filename, 'r') as f:
                    content = f.read()
                    self.bat_content_text.insert("1.0", content)
                self.update_output(f"Loaded {filename} into text view.\n", "success")
                self.logger.info(f"Displayed .bat file content: {filename}")
            except Exception as e:
                self.bat_content_text.insert("1.0", f"Error loading file: {str(e)}")
                self.update_output(f"Error loading .bat file: {str(e)}\n", "error")
                self.logger.error(f"Failed to load .bat file: {str(e)}")
            finally:
                self.bat_content_text.configure(state="disabled")
            # Parse for Treeview
            self.parse_fastboot_bat_file(filename)

    def parse_fastboot_bat_file(self, bat_path):
        """Parse .bat file and populate Treeview with fastboot flash commands."""
        try:
            self.fastboot_partition_table.delete(*self.fastboot_partition_table.get_children())
            bat_dir = os.path.dirname(bat_path)
            with open(bat_path, 'r') as f:
                lines = f.readlines()
            for line in lines:
                if "fastboot flash" in line.lower():
                    parts = line.strip().split()
                    if len(parts) >= 4:
                        partition = parts[-2]
                        img_file = parts[-1]
                        # Handle relative paths
                        full_img_path = os.path.join(bat_dir, img_file) if not os.path.isabs(img_file) else img_file
                        if os.path.exists(full_img_path):
                            size = os.path.getsize(full_img_path) / (1024 * 1024)  # Size in MB
                            iid = self.fastboot_partition_table.insert("", "end", values=("☐", os.path.basename(img_file), partition, f"{size:.2f}", full_img_path), tags=("unchecked",))
                            self.fastboot_partition_table.set(iid, "Select", "☐")  # Default unchecked
                        else:
                            self.update_output(f"Image not found: {full_img_path}\n", "warning", append=True)
            self.update_output(f"Parsed {bat_path} successfully.\n", "success", append=True)
            self.logger.info(f"Parsed .bat file for Treeview: {bat_path}")
        except Exception as e:
            self.update_output(f"Error parsing .bat file: {str(e)}\n", "error")
            self.logger.error(f"Failed to parse .bat file: {str(e)}")

    def toggle_fastboot_partition(self, event):
        """Toggle checkbox state in Fastboot partition Treeview."""
        item = self.fastboot_partition_table.identify_row(event.y)
        if not item:
            return
        column = self.fastboot_partition_table.identify_column(event.x)
        if column == "#1":  # Click on "Select" column
            current_state = self.fastboot_partition_table.item(item, "tags")[0]
            new_state = "checked" if current_state == "unchecked" else "unchecked"
            self.fastboot_partition_table.item(item, tags=(new_state,))
            self.fastboot_partition_table.set(item, "Select", "☑" if new_state == "checked" else "☐")

    def flash_fastboot_selected_images(self):
        """Flash all selected images from the Fastboot Treeview."""
        selected_items = [item for item in self.fastboot_partition_table.get_children() if "checked" in self.fastboot_partition_table.item(item, "tags")]
        if not selected_items:
            self.update_output("No images selected for flashing.\n", "warning")
            return
        if messagebox.askyesno("Confirm", f"Flash {len(selected_items)} selected partitions?"):
            self.status_bar.configure(text="Flashing Selected Fastboot Images...")
            self.start_progress()
            threading.Thread(target=self._flash_fastboot_selected_images_thread, args=(selected_items,), daemon=True).start()

    def _flash_fastboot_selected_images_thread(self, selected_items):
        """Thread to flash selected images with progress and speed tracking."""
        start_time = time.time()
        try:
            total_size = sum(float(self.fastboot_partition_table.item(item, "values")[3]) for item in selected_items)
            processed_size = 0
            for i, item in enumerate(selected_items):
                values = self.fastboot_partition_table.item(item, "values")
                file_name = values[1]
                partition = values[2]
                size = float(values[3])
                img_path = values[4]
                if os.path.exists(img_path):
                    self.update_output(f"Flashing {partition} with {file_name} ({size:.2f} MB)...\n", "info", append=True)
                    result = self.execute_subprocess(["fastboot", "flash", partition, img_path])
                    self.update_output(f"Result: {result}\n", "success", append=True)
                    processed_size += size
                    elapsed = time.time() - start_time
                    speed = processed_size / elapsed if elapsed > 0 else 0
                    self.update_progress((i + 1) / len(selected_items), speed)
                else:
                    self.update_output(f"Image not found: {img_path}\n", "error", append=True)
            self.update_output("Flashing completed successfully.\n", "success")
            self.logger.info(f"Flashed {len(selected_items)} partitions")
        except Exception as e:
            self.update_output(f"Error during flashing: {str(e)}\n", "error")
            self.logger.error(f"Flashing failed: {str(e)}")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Total Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_make_imei_root(self):
        imei1 = self.imei_root_entry1.get().strip()
        imei2 = self.imei_root_entry2.get().strip()
        if not imei1 or len(imei1) != 15 or not imei1.isdigit():
            self.update_output("IMEI 1 must be 15 digits.\n", "error")
            return
        if imei2 and (len(imei2) != 15 or not imei2.isdigit()):
            self.update_output("IMEI 2 must be 15 digits if provided.\n", "error")
            return
        if messagebox.askyesno("Confirm", f"Change IMEI (Root)?\nIMEI 1: {imei1}\nIMEI 2: {imei2 if imei2 else 'Not set'}"):
            self.make_imei_root(imei1, imei2)

    def make_imei_root(self, imei1, imei2):
        self.status_bar.configure(text="Setting IMEI (Root)...")
        self.start_progress()
        threading.Thread(target=self._make_imei_root_thread, args=(imei1, imei2), daemon=True).start()

    def _make_imei_root_thread(self, imei1, imei2):
        start_time = time.time()
        try:
            brand = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.manufacturer"]).strip().lower()
            model = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"]).strip()
            self.update_output(f"Device: {brand} {model}\n", "info", append=True)
            commands = []
            if "google" in brand:
                commands.extend([
                    ["adb", "shell", "su", "-c", f"echo {imei1} > /dev/block/bootdevice/by-name/modemst1"],
                    ["adb", "shell", "su", "-c", "sync"]
                ])
                if imei2:
                    commands.append(["adb", "shell", "su", "-c", f"echo {imei2} > /dev/block/bootdevice/by-name/modemst2"])
            else:
                commands.extend([
                    ["adb", "shell", "su", "-c", f"echo {imei1} > /dev/block/by-name/xbl_config"],
                    ["adb", "shell", "su", "-c", "sync"]
                ])
                if imei2:
                    commands.append(["adb", "shell", "su", "-c", f"echo {imei2} > /dev/block/by-name/xbl_config_2"])
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("IMEI set successfully (Root).\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_repair_imei_cpid_no_root(self):
        imei1 = self.imei_no_root_entry1.get().strip()
        imei2 = self.imei_no_root_entry2.get().strip()
        if not imei1 or len(imei1) != 15 or not imei1.isdigit():
            self.update_output("IMEI 1 must be 15 digits.\n", "error")
            return
        if imei2 and (len(imei2) != 15 or not imei2.isdigit()):
            self.update_output("IMEI 2 must be 15 digits if provided.\n", "error")
            return
        if messagebox.askyesno("Confirm", "Repair IMEI without root (experimental)? May fail or brick device."):
            self.repair_imei_cpid_no_root(imei1, imei2)

    def repair_imei_cpid_no_root(self, imei1, imei2):
        self.status_bar.configure(text="Repairing IMEI (No Root)...")
        self.start_progress()
        threading.Thread(target=self._repair_imei_cpid_no_root_thread, args=(imei1, imei2), daemon=True).start()

    def _repair_imei_cpid_no_root_thread(self, imei1, imei2):
        start_time = time.time()
        try:
            brand = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.manufacturer"]).strip().lower()
            model = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"]).strip()
            self.update_output(f"Device: {brand} {model}\n", "info", append=True)
            if "google" in brand:
                self.execute_subprocess(["adb", "shell", "setprop", "sys.usb.config", "diag,adb"])
                time.sleep(2)
                commands = [
                    ["adb", "shell", "echo", f"AT+EGMR=1,7,\"{imei1}\"", ">", "/dev/diag"]
                ]
                if imei2:
                    commands.append(["adb", "shell", "echo", f"AT+EGMR=1,10,\"{imei2}\"", ">", "/dev/diag"])
                for cmd in commands:
                    result = self.execute_subprocess(cmd)
                    self.update_output(f"{result}\n", "success", append=True)
                self.update_output("IMEI repair attempted (non-persistent). Reboot to check.\n", "warning")
            else:
                self.update_output("Non-root IMEI repair only supported for Google Pixel.\n", "error")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_disable_ota_update(self):
        if messagebox.askyesno("Confirm", "Disable OTA updates?"):
            self.disable_ota_update()

    def disable_ota_update(self):
        self.status_bar.configure(text="Disabling OTA...")
        self.start_progress()
        threading.Thread(target=self._disable_ota_update_thread, daemon=True).start()

    def _disable_ota_update_thread(self):
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "pm", "disable", "com.google.android.gms/.update.SystemUpdateService"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("OTA disabled.\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_enable_ota_update(self):
        if messagebox.askyesno("Confirm", "Enable OTA updates?"):
            self.enable_ota_update()

    def enable_ota_update(self):
        self.status_bar.configure(text="Enabling OTA...")
        self.start_progress()
        threading.Thread(target=self._enable_ota_update_thread, daemon=True).start()

    def _enable_ota_update_thread(self):
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "pm", "enable", "com.google.android.gms/.update.SystemUpdateService"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("OTA enabled.\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_kg_unlock(self):
        if messagebox.askyesno("Confirm", "Unlock KG? May void warranty."):
            self.kg_unlock()

    def kg_unlock(self):
        self.status_bar.configure(text="Unlocking KG...")
        self.start_progress()
        threading.Thread(target=self._kg_unlock_thread, daemon=True).start()

    def _kg_unlock_thread(self):
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "pm", "disable", "com.samsung.android.kgclient"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("KG unlock completed.\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def check_kg_status(self):
        self.status_bar.configure(text="Checking KG Status...")
        self.start_progress()
        threading.Thread(target=self._check_kg_status_thread, daemon=True).start()

    def _check_kg_status_thread(self):
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "shell", "getprop", "ro.knox.enroll"])
            self.update_output(f"KG Status: {result}\n", "info")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_enable_admin_lock(self):
        if messagebox.askyesno("Confirm", "Enable admin lock?"):
            self.enable_admin_lock()

    def enable_admin_lock(self):
        self.status_bar.configure(text="Enabling admin lock...")
        self.start_progress()
        threading.Thread(target=self._enable_admin_lock_thread, daemon=True).start()

    def _enable_admin_lock_thread(self):
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "dpm", "set-device-owner", "com.android.vending/.DeviceAdminReceiver"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("Admin lock enabled.\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_disable_admin_lock(self):
        if messagebox.askyesno("Confirm", "Disable admin lock?"):
            self.disable_admin_lock()

    def disable_admin_lock(self):
        self.status_bar.configure(text="Disabling admin lock...")
        self.start_progress()
        threading.Thread(target=self._disable_admin_lock_thread, daemon=True).start()

    def _disable_admin_lock_thread(self):
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "dpm", "remove-device-owner", "com.android.vending/.DeviceAdminReceiver"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("Admin lock disabled.\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def check_sim_bypass_compatibility(self):
        self.status_bar.configure(text="Checking SIM compatibility...")
        self.start_progress()
        threading.Thread(target=self._check_sim_bypass_compatibility_thread, daemon=True).start()

    def _check_sim_bypass_compatibility_thread(self):
        start_time = time.time()
        try:
            android_version = self.execute_subprocess(["adb", "shell", "getprop", "ro.build.version.release"]).strip()
            self.update_output(f"Android Version: {android_version}\n", "info")
            if int(android_version.split('.')[0]) <= 15:
                self.update_output("Version supported.\n", "success")
            else:
                self.update_output("Version may not be supported.\n", "warning")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_sim_network_bypass(self):
        if messagebox.askyesno("Confirm", "Unlock SIM network?"):
            self.sim_network_bypass()

    def sim_network_bypass(self):
        self.status_bar.configure(text="Bypassing SIM network...")
        self.start_progress()
        threading.Thread(target=self._sim_network_bypass_thread, daemon=True).start()

    def _sim_network_bypass_thread(self):
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "cmd", "appops", "set", "com.google.android.apps.work.oobconfig", "WAKE_LOCK", "deny"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{result}\n", "success", append=True)
            self.update_output("SIM bypass completed.\n", "success")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def refresh_devices(self):
        self.status_bar.configure(text="Refreshing devices...")
        self.start_progress()
        threading.Thread(target=self._refresh_devices_thread, daemon=True).start()

    def _refresh_devices_thread(self):
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "devices"])
            devices = [line.split("\t")[0] for line in result.splitlines()[1:] if line.strip() and "\tdevice" in line]
            if devices:
                self.device_dropdown.configure(values=devices)
                self.device_var.set(devices[0])
            else:
                self.device_dropdown.configure(values=["No Device"])
                self.device_var.set("No Device")
            self.update_output(f"Devices: {result}\n", "info")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n", "error")
        finally:
            elapsed = time.time() - start_time
            self.update_output(f"Time: {elapsed:.3f}s\n", "info", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def show_about(self):
        messagebox.showinfo(
            "About",
            f"Professional Android Tool v2.9\nBy Shamim\nWebsite: shamimhossain.com.bd\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    def show_help(self):
        help_text = (
            "Professional Android Tool v2.9 - Help\n\n"
            "1. ADB Tab:\n"
            "   - Device Operations: Get info or reboot device.\n"
            "   - APK Installation: Install or sideload APKs.\n"
            "   - IMEI Repair: Set IMEI with root or attempt non-root repair (Google Pixel).\n"
            "   - SIM Network Bypass: Check and unlock SIM.\n"
            "   - OTA Update Control: Enable/disable OTA updates.\n"
            "   - Samsung KG Unlock: Unlock Knox Guard.\n"
            "   - Admin Lock/Demo: Enable/disable admin lock.\n\n"
            "2. Fastboot Tab:\n"
            "   - Fastboot Operations: Unlock/lock bootloader, reboot, get info.\n"
            "   - Partition Flashing: Browse .bat file to view its text and select partitions in Treeview, then flash selected.\n\n"
            "3. Recovery Tab:\n"
            "   - Recovery Operations: Reboot to recovery or check status.\n\n"
            "Tips:\n"
            "   - Use the text widget to review .bat file contents.\n"
            "   - Checkboxes in Treeview select partitions to flash.\n"
            "   - Ensure device is in Fastboot mode for flashing."
        )
        messagebox.showinfo("Help", help_text)

if __name__ == "__main__":
    root = ctk.CTk()
    app = ADBFastbootTool(root)
    root.mainloop()