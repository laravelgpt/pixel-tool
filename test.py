import customtkinter as ctk
from tkinter import messagebox, filedialog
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

class ADBFastbootTool:
    def __init__(self, root):
        self.root = root
        self.root.title("SHAMIM - Professional Android Tool v2.5")
        self.root.geometry("1200x800")
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=7)  # 70% left
        self.root.grid_columnconfigure(1, weight=3)  # 30% right

        # Set customtkinter appearance
        ctk.set_appearance_mode("dark")
        self.color_theme = ctk.StringVar(value="green")
        ctk.set_default_color_theme(self.color_theme.get())

        # Setup logging
        logging.basicConfig(
            filename="android_tool.log",
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s"
        )
        self.logger = logging.getLogger()

        # Initialize output_text
        self.output_text = None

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

        # Progress Bar with Percentage
        self.progress_frame = ctk.CTkFrame(self.right_frame)
        self.progress_frame.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        self.progress_frame.grid_columnconfigure(0, weight=1)
        self.progress = ctk.CTkProgressBar(self.progress_frame, mode="determinate")
        self.progress.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        self.progress.set(0)
        self.progress_label = ctk.CTkLabel(self.progress_frame, text="0%", font=("Helvetica", 10), text_color="white")
        self.progress_label.grid(row=0, column=1, padx=5, pady=5)
        self.progress_running = False

        # Status Bar
        self.status_bar = ctk.CTkLabel(root, text="Ready", font=("Helvetica", 10), fg_color="#2a9d8f", text_color="white")
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

        # About Button
        ctk.CTkButton(root, text="About", command=self.show_about, fg_color="#2a9d8f", hover_color="#218c81").grid(row=3, column=0, columnspan=2, pady=5, sticky="ew")

        # Setup tabs
        self.setup_adb_tab()
        self.setup_fastboot_tab()
        self.setup_recovery_tab()

        self.change_theme(self.color_theme.get())
        self.root.after(0, self.check_and_install_adb_fastboot)

    def change_theme(self, theme):
        """Change the application theme."""
        ctk.set_default_color_theme(theme)
        self.theme_menu.set(theme)
        self.root.update()

    def check_and_install_adb_fastboot(self):
        """Check and install ADB/Fastboot if missing."""
        try:
            adb_version = self.execute_subprocess(["adb", "--version"])
            self.logger.info(f"ADB Version:\n{adb_version}")
            self.update_output(f"ADB Version:\n{adb_version}\n")
        except Exception as e:
            self.logger.error(f"ADB not found: {str(e)}")
            self.update_output("ADB not found. Attempting installation...\n")
            if messagebox.askyesno("ADB Not Found", "ADB is missing. Install automatically? (Requires internet)"):
                self.install_adb_automatically()
            else:
                messagebox.showerror("Error", "ADB required. Install manually and restart.")
                sys.exit(1)

        try:
            fastboot_version = self.execute_subprocess(["fastboot", "--version"])
            self.logger.info(f"Fastboot Version:\n{fastboot_version}")
            self.update_output(f"Fastboot Version:\n{fastboot_version}\n")
        except Exception as e:
            self.logger.error(f"Fastboot not found: {str(e)}")
            self.update_output("Fastboot not found. Attempting installation...\n")
            if messagebox.askyesno("Fastboot Not Found", "Fastboot is missing. Install automatically? (Requires internet)"):
                self.install_adb_automatically()
            else:
                messagebox.showerror("Error", "Fastboot required. Install manually and restart.")
                sys.exit(1)

    def install_adb_automatically(self):
        """Automatically install ADB/Fastboot."""
        self.status_bar.configure(text="Installing ADB/Fastboot...")
        self.start_progress()
        try:
            os_name = platform.system().lower()
            if os_name == "windows":
                url = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
                extract_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Android", "platform-tools")
            elif os_name == "darwin":
                url = "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip"
                extract_dir = os.path.join(os.path.expanduser("~"), "Library", "Android", "platform-tools")
            elif os_name == "linux":
                url = "https://dl.google.com/android/repository/platform-tools-latest-linux.zip"
                extract_dir = os.path.join(os.path.expanduser("~"), "Android", "platform-tools")
            else:
                raise Exception(f"Unsupported OS: {os_name}")

            os.makedirs(extract_dir, exist_ok=True)
            zip_path = os.path.join(extract_dir, "platform-tools.zip")
            response = requests.get(url, stream=True)
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            with open(zip_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            self.update_progress(downloaded / total_size)

            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(extract_dir)
            os.remove(zip_path)
            os.environ["PATH"] += os.pathsep + extract_dir
            self.update_output(f"ADB/Fastboot installed to {extract_dir}\n")
            self.logger.info(f"ADB/Fastboot installed to {extract_dir}")

            adb_version = self.execute_subprocess(["adb", "--version"])
            fastboot_version = self.execute_subprocess(["fastboot", "--version"])
            self.update_output(f"ADB: {adb_version}\nFastboot: {fastboot_version}\n")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Install failed: {str(e)}")
            messagebox.showerror("Error", f"Install failed: {str(e)}. Install manually.")
        finally:
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def validate_imei(self, value):
        """Validate IMEI input: 15 digits only."""
        if len(value) > 15:
            return False
        return value.isdigit() or value == ""

    def setup_adb_tab(self):
        """Setup ADB tab with updated OTA and Admin Lock sections."""
        adb_main_frame = ctk.CTkFrame(self.adb_tab)
        adb_main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        for i in range(4):
            adb_main_frame.grid_rowconfigure(i, weight=1)
        adb_main_frame.grid_columnconfigure(0, weight=1)
        adb_main_frame.grid_columnconfigure(1, weight=1)

        # Row 0, Column 0: Device Operations
        device_ops_frame = ctk.CTkFrame(adb_main_frame)
        device_ops_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        device_ops_frame.grid_columnconfigure(0, weight=1)
        device_ops_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(device_ops_frame, text="Device Operations", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(device_ops_frame, text="ℹ️ Info", command=lambda: self.execute_adb_command(["adb", "shell", "getprop"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(device_ops_frame, text="🔄 Reboot", command=lambda: self.execute_adb_command(["adb", "reboot"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Row 0, Column 1: APK Installation
        apk_frame = ctk.CTkFrame(adb_main_frame)
        apk_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        apk_frame.grid_columnconfigure(0, weight=1)
        apk_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(apk_frame, text="APK Installation", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(apk_frame, text="📦 Install", command=self.install_apk, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(apk_frame, text="📥 Sideload", command=self.sideload_apk, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Row 1, Column 0: IMEI Repair (Root)
        imei_root_frame = ctk.CTkFrame(adb_main_frame)
        imei_root_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        imei_root_frame.grid_columnconfigure(0, weight=2)
        imei_root_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(imei_root_frame, text="IMEI Repair (Root)", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        vcmd = (self.root.register(self.validate_imei), '%P')
        input_frame = ctk.CTkFrame(imei_root_frame)
        input_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        input_frame.grid_columnconfigure(0, weight=1)
        self.imei_root_entry1 = ctk.CTkEntry(input_frame, width=200, placeholder_text="IMEI 1 (15 digits)", validate="key", validatecommand=vcmd)
        self.imei_root_entry1.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        self.imei_root_entry2 = ctk.CTkEntry(input_frame, width=200, placeholder_text="IMEI 2 (optional)", validate="key", validatecommand=vcmd)
        self.imei_root_entry2.grid(row=1, column=0, padx=2, pady=2, sticky="ew")
        button_frame = ctk.CTkFrame(imei_root_frame)
        button_frame.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        button_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(button_frame, text="📡 Diag", command=self.enable_diag_port_root, fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        ctk.CTkButton(button_frame, text="📝 Set", command=self.confirm_make_imei_root, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=2, pady=2, sticky="ew")

        # Row 1, Column 1: IMEI Repair (No Root)
        imei_no_root_frame = ctk.CTkFrame(adb_main_frame)
        imei_no_root_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        imei_no_root_frame.grid_columnconfigure(0, weight=2)
        imei_no_root_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(imei_no_root_frame, text="IMEI Repair (No Root)", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        input_frame_nr = ctk.CTkFrame(imei_no_root_frame)
        input_frame_nr.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        input_frame_nr.grid_columnconfigure(0, weight=1)
        self.imei_no_root_entry1 = ctk.CTkEntry(input_frame_nr, width=200, placeholder_text="IMEI 1 (15 digits)", validate="key", validatecommand=vcmd)
        self.imei_no_root_entry1.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        self.imei_no_root_entry2 = ctk.CTkEntry(input_frame_nr, width=200, placeholder_text="IMEI 2 (optional)", validate="key", validatecommand=vcmd)
        self.imei_no_root_entry2.grid(row=1, column=0, padx=2, pady=2, sticky="ew")
        button_frame_nr = ctk.CTkFrame(imei_no_root_frame)
        button_frame_nr.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        button_frame_nr.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(button_frame_nr, text="📡 Diag", command=self.enable_diag_port_no_root, fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        ctk.CTkButton(button_frame_nr, text="📝 Repair", command=self.confirm_repair_imei_cpid_no_root, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=2, pady=2, sticky="ew")

        # Row 2, Column 0: SIM Network Bypass
        sim_bypass_frame = ctk.CTkFrame(adb_main_frame)
        sim_bypass_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)
        sim_bypass_frame.grid_columnconfigure(0, weight=1)
        sim_bypass_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(sim_bypass_frame, text="SIM Network Bypass", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(sim_bypass_frame, text="📱 Check", command=self.check_sim_bypass_compatibility, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(sim_bypass_frame, text="🔓 Unlock", command=self.confirm_sim_network_bypass, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.sim_bypass_model_var = ctk.StringVar(value="Pixel 3")
        models = ["Pixel 3", "Pixel 4", "Pixel 5", "Pixel 6", "Pixel 7", "Pixel 8", "Pixel 9"]
        self.sim_bypass_model_dropdown = ctk.CTkComboBox(sim_bypass_frame, variable=self.sim_bypass_model_var, values=models, width=200)
        self.sim_bypass_model_dropdown.grid(row=2, column=0, columnspan=2, padx=5, pady=2, sticky="ew")

        # Row 2, Column 1: OTA Update Control (Updated)
        ota_frame = ctk.CTkFrame(adb_main_frame)
        ota_frame.grid(row=2, column=1, sticky="nsew", padx=5, pady=5)
        ota_frame.grid_columnconfigure(0, weight=1)
        ota_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(ota_frame, text="OTA Update Control", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(ota_frame, text="🚫 Disable", command=self.confirm_disable_ota_update, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(ota_frame, text="✅ Enable", command=self.confirm_enable_ota_update, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Row 3, Column 0: KG Unlock
        kg_frame = ctk.CTkFrame(adb_main_frame)
        kg_frame.grid(row=3, column=0, sticky="nsew", padx=5, pady=5)
        kg_frame.grid_columnconfigure(0, weight=1)
        kg_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(kg_frame, text="KG Unlock", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(kg_frame, text="🔓 Unlock", command=self.confirm_kg_unlock, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(kg_frame, text="ℹ️ Status", command=self.check_kg_status, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Row 3, Column 1: Admin Lock/Demo (Updated)
        admin_frame = ctk.CTkFrame(adb_main_frame)
        admin_frame.grid(row=3, column=1, sticky="nsew", padx=5, pady=5)
        admin_frame.grid_columnconfigure(0, weight=1)
        admin_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(admin_frame, text="Admin Lock/Demo", font=("Helvetica", 12, "bold"), text_color="white").grid(row=0, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        ctk.CTkButton(admin_frame, text="🔒 Enable", command=self.confirm_enable_admin_lock, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(admin_frame, text="🔓 Disable", command=self.confirm_disable_admin_lock, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=1, padx=5, pady=5, sticky="ew")

    def setup_fastboot_tab(self):
        """Setup Fastboot tab."""
        fastboot_frame = ctk.CTkFrame(self.fastboot_tab)
        fastboot_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        fastboot_frame.grid_rowconfigure(5, weight=1)
        fastboot_frame.grid_columnconfigure(0, weight=1)

        commands = [
            ("🔓 Unlock Bootloader", lambda: self.execute_fastboot_command(["fastboot", "oem", "unlock"]), "Unlock bootloader."),
            ("🔒 Lock Bootloader", lambda: self.execute_fastboot_command(["fastboot", "oem", "lock"]), "Lock bootloader."),
            ("🔄 Reboot", lambda: self.execute_fastboot_command(["fastboot", "reboot"]), "Reboot device."),
            ("ℹ️ Device Info", lambda: self.execute_fastboot_command(["fastboot", "getvar", "all"]), "Get device info."),
            ("🛠️ Flash Factory", lambda: self.flash_factory_image, "Flash factory image.")
        ]
        for i, (text, cmd, tip) in enumerate(commands):
            btn = ctk.CTkButton(fastboot_frame, text=text, command=cmd, fg_color="#2a9d8f", hover_color="#218c81")
            btn.grid(row=i, column=0, padx=5, pady=5, sticky="ew")
            self.create_tooltip(btn, tip)

        # Flash Tools
        flash_frame = ctk.CTkFrame(self.fastboot_tab)
        flash_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        flash_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(flash_frame, text="Boot Image:", text_color="white").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.boot_image_entry = ctk.CTkEntry(flash_frame, width=250)
        self.boot_image_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ctk.CTkButton(flash_frame, text="📂 Browse", command=lambda: self.browse_file(self.boot_image_entry), fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        ctk.CTkButton(flash_frame, text="💾 Flash Boot", command=self.flash_image_boot, fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky="ew")

    def setup_recovery_tab(self):
        """Setup Recovery tab."""
        recovery_frame = ctk.CTkFrame(self.recovery_tab)
        recovery_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        recovery_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkButton(recovery_frame, text="🔄 Reboot Recovery", command=lambda: self.execute_adb_command(["adb", "reboot", "recovery"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=0, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(recovery_frame, text="ℹ️ Check Recovery", command=lambda: self.execute_adb_command(["adb", "shell", "recovery", "--check"]), fg_color="#2a9d8f", hover_color="#218c81").grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
        ctk.CTkLabel(recovery_frame, text="Recovery Image:", text_color="white").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.recovery_image_entry = ctk.CTkEntry(recovery_frame, width=250)
        self.recovery_image_entry.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        ctk.CTkButton(recovery_frame, text="📂 Browse", command=lambda: self.browse_file(self.recovery_image_entry), fg_color="#2a9d8f", hover_color="#218c81").grid(row=2, column=2, padx=5, pady=5, sticky="e")
        ctk.CTkButton(recovery_frame, text="💾 Flash Recovery", command=self.flash_recovery_image, fg_color="#2a9d8f", hover_color="#218c81").grid(row=3, column=0, columnspan=3, padx=5, pady=5, sticky="ew")

    def create_tooltip(self, widget, text):
        """Create a tooltip."""
        def show(event):
            x, y = widget.winfo_pointerxy()
            self.tooltip = ctk.CTkToplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{x+10}+{y+10}")
            label = ctk.CTkLabel(self.tooltip, text=text, fg_color="#ffffe0", text_color="black")
            label.pack()

        def hide(event):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()

        widget.bind("<Enter>", show)
        widget.bind("<Leave>", hide)

    def start_progress(self):
        """Start progress bar."""
        if not self.progress_running:
            self.progress_running = True
            self.progress.set(0)
            self.progress_label.configure(text="0%")

    def stop_progress(self):
        """Stop progress bar."""
        if self.progress_running:
            self.progress_running = False
            self.progress.set(1)
            self.progress_label.configure(text="100%")

    def update_progress(self, value):
        """Update progress bar."""
        if self.progress_running:
            self.progress.set(value)
            self.progress_label.configure(text=f"{int(value * 100)}%")

    def execute_subprocess(self, command, retries=2, delay=1):
        """Execute a subprocess command."""
        for attempt in range(retries + 1):
            try:
                command = [str(arg) for arg in command]
                result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
                if result.returncode != 0:
                    raise subprocess.CalledProcessError(result.returncode, command, result.stdout, result.stderr)
                return result.stdout
            except Exception as e:
                self.logger.error(f"Command {command} failed: {str(e)}")
                if attempt == retries:
                    raise Exception(f"Command {command} failed: {str(e)}")
                time.sleep(delay)
        return None

    def update_output(self, message, append=False):
        """Update output log."""
        if self.output_text is None:
            print(message)
            return
        if append:
            self.output_text.insert(ctk.END, message)
        else:
            self.output_text.delete("1.0", ctk.END)
            self.output_text.insert(ctk.END, message)
        self.output_text.see(ctk.END)

    def execute_adb_command(self, command):
        """Execute ADB command."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Executing ADB...")
        self.start_progress()
        threading.Thread(target=self._execute_adb_command_thread, args=(command,), daemon=True).start()

    def _execute_adb_command_thread(self, command):
        """Thread for ADB command."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(command)
            self.update_output(result)
            self.logger.info(f"ADB {command}: {result}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"ADB {command} failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def execute_fastboot_command(self, command):
        """Execute Fastboot command."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Executing Fastboot...")
        self.start_progress()
        threading.Thread(target=self._execute_fastboot_command_thread, args=(command,), daemon=True).start()

    def _execute_fastboot_command_thread(self, command):
        """Thread for Fastboot command."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(command)
            self.update_output(result)
            self.logger.info(f"Fastboot {command}: {result}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Fastboot {command} failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def install_apk(self):
        """Install APK."""
        apk_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if apk_path and os.path.exists(apk_path):
            self.execute_adb_command(["adb", "install", "-r", apk_path])
        else:
            self.update_output("Error: Invalid APK path.\n")

    def sideload_apk(self):
        """Sideload APK via recovery."""
        apk_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if apk_path and os.path.exists(apk_path):
            self.execute_adb_command(["adb", "sideload", apk_path])
        else:
            self.update_output("Error: Invalid APK path.\n")

    def browse_file(self, entry):
        """Browse for file."""
        filename = filedialog.askopenfilename(filetypes=[("Image files", "*.img"), ("ZIP files", "*.zip")])
        if filename:
            entry.delete(0, ctk.END)
            entry.insert(0, filename)

    def flash_image_boot(self):
        """Flash boot image."""
        image_path = self.boot_image_entry.get()
        if image_path and os.path.exists(image_path):
            self.execute_fastboot_command(["fastboot", "flash", "boot", image_path])
        else:
            self.update_output("Error: Invalid boot image path.\n")

    def flash_factory_image(self):
        """Flash factory image."""
        zip_path = filedialog.askopenfilename(filetypes=[("ZIP files", "*.zip")])
        if zip_path and os.path.exists(zip_path):
            self.status_bar.configure(text="Flashing factory image...")
            self.start_progress()
            threading.Thread(target=self._flash_factory_image_thread, args=(zip_path,), daemon=True).start()
        else:
            self.update_output("Error: Invalid factory image path.\n")

    def _flash_factory_image_thread(self, zip_path):
        """Thread for flashing factory image."""
        start_time = time.time()
        try:
            temp_dir = "temp_factory_image"
            os.makedirs(temp_dir, exist_ok=True)
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(temp_dir)
            flash_script = os.path.join(temp_dir, "flash-all.sh" if platform.system() != "Windows" else "flash-all.bat")
            if os.path.exists(flash_script):
                self.execute_fastboot_command([flash_script])
            else:
                self.update_output("Error: No flash script found in ZIP.\n")
            shutil.rmtree(temp_dir)
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Factory flash failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def flash_recovery_image(self):
        """Flash recovery image."""
        image_path = self.recovery_image_entry.get()
        if image_path and os.path.exists(image_path):
            self.execute_fastboot_command(["fastboot", "flash", "recovery", image_path])
        else:
            self.update_output("Error: Invalid recovery image path.\n")

    def enable_diag_port_root(self):
        """Enable diag port with root."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Enabling diag port (Root)...")
        self.start_progress()
        threading.Thread(target=self._enable_diag_port_root_thread, daemon=True).start()

    def _enable_diag_port_root_thread(self):
        """Thread for enabling diag port with root."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "shell", "su", "-c", "setprop sys.usb.config diag,adb"])
            self.update_output("Diag Port Enabled (Root)\n" + result)
            self.logger.info("Diag Port Enabled (Root)")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Diag port (Root) failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_make_imei_root(self):
        """Confirm IMEI change with root."""
        imei1 = self.imei_root_entry1.get().strip()
        imei2 = self.imei_root_entry2.get().strip()
        if not imei1 or len(imei1) != 15 or not imei1.isdigit():
            self.update_output("Error: IMEI 1 must be exactly 15 digits.\n")
            return
        if imei2 and (len(imei2) != 15 or not imei2.isdigit()):
            self.update_output("Error: IMEI 2 must be exactly 15 digits if provided.\n")
            return
        if messagebox.askyesno("Confirm", f"Change IMEI? (Risky)\nIMEI 1: {imei1}\nIMEI 2: {imei2 if imei2 else 'Not set'}"):
            self.make_imei_root(imei1, imei2)

    def make_imei_root(self, imei1, imei2):
        """Set IMEI with root."""
        self.status_bar.configure(text="Setting IMEI (Root)...")
        self.start_progress()
        threading.Thread(target=self._make_imei_root_thread, args=(imei1, imei2), daemon=True).start()

    def _make_imei_root_thread(self, imei1, imei2):
        """Thread for setting IMEI with root."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "shell", "su", "-c", f"echo {imei1} > /dev/block/by-name/xbl_config"])
            output = f"IMEI 1 set to {imei1}\n" + result
            if imei2:
                result2 = self.execute_subprocess(["adb", "shell", "su", "-c", f"echo {imei2} > /dev/block/by-name/xbl_config_2"])
                output += f"\nIMEI 2 set to {imei2}\n" + result2
            self.update_output(output)
            self.logger.info(f"IMEI set: {imei1}" + (f", {imei2}" if imei2 else ""))
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"IMEI set failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def enable_diag_port_no_root(self):
        """Enable diag port without root."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Enabling diag port (No Root)...")
        self.start_progress()
        threading.Thread(target=self._enable_diag_port_no_root_thread, daemon=True).start()

    def _enable_diag_port_no_root_thread(self):
        """Thread for enabling diag port without root."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "shell", "setprop sys.usb.config diag,adb"])
            self.update_output("Diag Port Enabled (No Root)\n" + result)
            self.logger.info("Diag Port Enabled (No Root)")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Diag port (No Root) failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_repair_imei_cpid_no_root(self):
        """Confirm IMEI repair without root."""
        imei1 = self.imei_no_root_entry1.get().strip()
        imei2 = self.imei_no_root_entry2.get().strip()
        if not imei1 or len(imei1) != 15 or not imei1.isdigit():
            self.update_output("Error: IMEI 1 must be exactly 15 digits.\n")
            return
        if imei2 and (len(imei2) != 15 or not imei2.isdigit()):
            self.update_output("Error: IMEI 2 must be exactly 15 digits if provided.\n")
            return
        if messagebox.askyesno("Confirm", "IMEI repair without root may fail or brick device. Proceed?"):
            self.repair_imei_cpid_no_root(imei1, imei2)

    def repair_imei_cpid_no_root(self, imei1, imei2):
        """Repair IMEI without root."""
        self.status_bar.configure(text="Repairing IMEI (No Root)...")
        self.start_progress()
        threading.Thread(target=self._repair_imei_cpid_no_root_thread, args=(imei1, imei2), daemon=True).start()

    def _repair_imei_cpid_no_root_thread(self, imei1, imei2):
        """Thread for IMEI repair without root."""
        start_time = time.time()
        try:
            device_info = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"])
            tensor_models = ["Pixel 6", "Pixel 7", "Pixel 8", "Pixel 9"]
            if any(model in device_info for model in tensor_models):
                self.update_output("Error: Unsupported on Tensor devices without root.\n")
            else:
                self.update_output("Attempting repair (experimental)...\n")
                # Placeholder for actual non-root IMEI repair (not implemented due to security)
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"IMEI repair failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def check_sim_bypass_compatibility(self):
        """Check SIM bypass compatibility."""
        self.status_bar.configure(text="Checking compatibility...")
        self.start_progress()
        threading.Thread(target=self._check_sim_bypass_compatibility_thread, daemon=True).start()

    def _check_sim_bypass_compatibility_thread(self):
        """Thread for checking SIM bypass compatibility."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "devices"])
            if "device" not in result:
                self.update_output("Error: No device detected.\n")
                return
            android_version = self.execute_subprocess(["adb", "shell", "getprop", "ro.build.version.release"]).strip()
            self.update_output(f"Android Version: {android_version}\n")
            if int(android_version.split('.')[0]) <= 15:
                self.update_output("Version supported.\n")
            else:
                self.update_output("Warning: Version may not be supported.\n")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Compatibility check failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_sim_network_bypass(self):
        """Confirm SIM network bypass."""
        model = self.sim_bypass_model_var.get()
        if messagebox.askyesno("Confirm", f"Unlock SIM for {model}?"):
            self.sim_network_bypass(model)

    def sim_network_bypass(self, model):
        """Perform SIM network bypass."""
        self.status_bar.configure(text=f"Bypassing SIM for {model}...")
        self.start_progress()
        threading.Thread(target=self._sim_network_bypass_thread, args=(model,), daemon=True).start()

    def _sim_network_bypass_thread(self, model):
        """Thread for SIM network bypass."""
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "cmd", "appops", "set", "com.google.android.apps.work.oobconfig", "WAKE_LOCK", "deny"],
                ["adb", "shell", "cmd", "appops", "set", "com.google.android.apps.work.oobconfig", "RUN_IN_BACKGROUND", "deny"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{' '.join(cmd)}: {result}\n", append=True)
            self.update_output("SIM bypass completed.\n")
            self.logger.info(f"SIM bypass for {model} completed")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"SIM bypass failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_disable_ota_update(self):
        """Confirm OTA update disable."""
        if messagebox.askyesno("Confirm", "Disabling OTA updates may prevent security patches. Proceed?"):
            self.disable_ota_update()

    def disable_ota_update(self):
        """Disable OTA updates for all brands."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Disabling OTA...")
        self.start_progress()
        threading.Thread(target=self._disable_ota_update_thread, daemon=True).start()

    def _disable_ota_update_thread(self):
        """Thread for disabling OTA updates with brand-specific logic."""
        start_time = time.time()
        try:
            # Detect device brand
            brand = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.manufacturer"]).strip().lower()
            model = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"]).strip()
            self.update_output(f"Detected: {brand} {model}\n", append=True)

            commands = []
            if "samsung" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.wssyncmldm"],
                    ["adb", "shell", "pm", "disable", "com.sec.android.soagent"]
                ]
            elif "xiaomi" in brand or "redmi" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.xiaomi.micloudsync"],
                    ["adb", "shell", "pm", "disable", "com.miui.cloudbackup"]
                ]
            elif "realme" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.oplus.ota"],
                    ["adb", "shell", "pm", "disable", "com.oplus.otaui"]
                ]
            elif "oppo" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.oppo.ota"],
                    ["adb", "shell", "pm", "disable", "com.oppo.otaui"]
                ]
            elif "oneplus" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.oneplus.opbackup"],
                    ["adb", "shell", "pm", "disable", "com.oneplus.ota"]
                ]
            elif "vivo" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.vivo.ota"],
                    ["adb", "shell", "pm", "disable", "com.bbk.updater"]
                ]
            elif "tecno" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.transsion.ota"],
                    ["adb", "shell", "pm", "disable", "com.transsion.updater"]
                ]
            elif "infinix" in brand:
                commands = [
                    ["adb", "shell", "pm", "disable", "com.transsion.ota"],
                    ["adb", "shell", "pm", "disable", "com.infinix.updater"]
                ]
            else:  # Generic fallback for other brands
                commands = [
                    ["adb", "shell", "pm", "disable", "com.google.android.gms/.update.SystemUpdateService"],
                    ["adb", "shell", "pm", "disable", "com.android.vending/.updates.UpdateService"]
                ]

            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{' '.join(cmd)}: {result}\n", append=True)
            self.update_output("OTA updates disabled.\n")
            self.logger.info(f"OTA disabled for {brand} {model}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"OTA disable failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_enable_ota_update(self):
        """Confirm OTA update enable."""
        if messagebox.askyesno("Confirm", "Enable OTA updates?"):
            self.enable_ota_update()

    def enable_ota_update(self):
        """Enable OTA updates for all brands."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Enabling OTA...")
        self.start_progress()
        threading.Thread(target=self._enable_ota_update_thread, daemon=True).start()

    def _enable_ota_update_thread(self):
        """Thread for enabling OTA updates with brand-specific logic."""
        start_time = time.time()
        try:
            # Detect device brand
            brand = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.manufacturer"]).strip().lower()
            model = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"]).strip()
            self.update_output(f"Detected: {brand} {model}\n", append=True)

            commands = []
            if "samsung" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.wssyncmldm"],
                    ["adb", "shell", "pm", "enable", "com.sec.android.soagent"]
                ]
            elif "xiaomi" in brand or "redmi" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.xiaomi.micloudsync"],
                    ["adb", "shell", "pm", "enable", "com.miui.cloudbackup"]
                ]
            elif "realme" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.oplus.ota"],
                    ["adb", "shell", "pm", "enable", "com.oplus.otaui"]
                ]
            elif "oppo" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.oppo.ota"],
                    ["adb", "shell", "pm", "enable", "com.oppo.otaui"]
                ]
            elif "oneplus" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.oneplus.opbackup"],
                    ["adb", "shell", "pm", "enable", "com.oneplus.ota"]
                ]
            elif "vivo" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.vivo.ota"],
                    ["adb", "shell", "pm", "enable", "com.bbk.updater"]
                ]
            elif "tecno" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.transsion.ota"],
                    ["adb", "shell", "pm", "enable", "com.transsion.updater"]
                ]
            elif "infinix" in brand:
                commands = [
                    ["adb", "shell", "pm", "enable", "com.transsion.ota"],
                    ["adb", "shell", "pm", "enable", "com.infinix.updater"]
                ]
            else:  # Generic fallback for other brands
                commands = [
                    ["adb", "shell", "pm", "enable", "com.google.android.gms/.update.SystemUpdateService"],
                    ["adb", "shell", "pm", "enable", "com.android.vending/.updates.UpdateService"]
                ]

            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{' '.join(cmd)}: {result}\n", append=True)
            self.update_output("OTA updates enabled.\n")
            self.logger.info(f"OTA enabled for {brand} {model}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"OTA enable failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def check_ota_status(self):
        """Check OTA status."""
        self.status_bar.configure(text="Checking OTA status...")
        self.start_progress()
        threading.Thread(target=self._check_ota_status_thread, daemon=True).start()

    def _check_ota_status_thread(self):
        """Thread for checking OTA status."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "shell", "pm", "list", "packages", "-d"])
            self.update_output(f"Disabled packages:\n{result}\n")
            self.logger.info("OTA status checked")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"OTA status check failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_kg_unlock(self):
        """Confirm KG unlock."""
        if messagebox.askyesno("Confirm", "Unlocking KG may void warranty. Proceed?"):
            self.kg_unlock()

    def kg_unlock(self):
        """Unlock KG."""
        self.status_bar.configure(text="Unlocking KG...")
        self.start_progress()
        threading.Thread(target=self._kg_unlock_thread, daemon=True).start()

    def _kg_unlock_thread(self):
        """Thread for KG unlock."""
        start_time = time.time()
        try:
            commands = [
                ["adb", "shell", "pm", "disable", "com.samsung.android.kgclient"],
                ["adb", "shell", "settings", "put", "global", "knoxguard_service", "0"]
            ]
            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{' '.join(cmd)}: {result}\n", append=True)
            self.update_output("KG unlock completed.\n")
            self.logger.info("KG unlock completed")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"KG unlock failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def check_kg_status(self):
        """Check KG status."""
        self.status_bar.configure(text="Checking KG status...")
        self.start_progress()
        threading.Thread(target=self._check_kg_status_thread, daemon=True).start()

    def _check_kg_status_thread(self):
        """Thread for checking KG status."""
        start_time = time.time()
        try:
            result = self.execute_subprocess(["adb", "shell", "getprop", "ro.knox.enroll"])
            self.update_output(f"KG Status:\n{result}\n")
            self.logger.info("KG status checked")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"KG status check failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_enable_admin_lock(self):
        """Confirm enabling admin lock/demo mode."""
        if messagebox.askyesno("Confirm", "Enable admin lock or demo mode? This may restrict device access."):
            self.enable_admin_lock()

    def enable_admin_lock(self):
        """Enable admin lock/demo mode for all brands."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Enabling admin lock...")
        self.start_progress()
        threading.Thread(target=self._enable_admin_lock_thread, daemon=True).start()

    def _enable_admin_lock_thread(self):
        """Thread for enabling admin lock/demo mode with brand-specific logic."""
        start_time = time.time()
        try:
            # Detect device brand
            brand = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.manufacturer"]).strip().lower()
            model = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"]).strip()
            self.update_output(f"Detected: {brand} {model}\n", append=True)

            commands = []
            if "samsung" in brand:
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.samsung.android.knox.containercore/.KnoxDeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "global", "demo_mode", "1"]
                ]
            elif "xiaomi" in brand or "redmi" in brand:
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.miui.securitycenter/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "demo_mode_enabled", "1"]
                ]
            elif "realme" in brand or "oppo" in brand:
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.oplus.securitycenter/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "oppo_demo_mode", "1"]
                ]
            elif "oneplus" in brand:
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.oneplus.security/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "oneplus_demo_mode", "1"]
                ]
            elif "vivo" in brand:
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.vivo.security/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "vivo_demo_mode", "1"]
                ]
            elif "tecno" in brand or "infinix" in brand:
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.transsion.security/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "transsion_demo_mode", "1"]
                ]
            else:  # Generic fallback
                commands = [
                    ["adb", "shell", "dpm", "set-device-owner", "com.android.vending/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "global", "demo_mode", "1"]
                ]

            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{' '.join(cmd)}: {result}\n", append=True)
            self.update_output("Admin lock/demo mode enabled.\n")
            self.logger.info(f"Admin lock enabled for {brand} {model}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Admin lock enable failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def confirm_disable_admin_lock(self):
        """Confirm disabling admin lock/demo mode."""
        if messagebox.askyesno("Confirm", "Disable admin lock or demo mode?"):
            self.disable_admin_lock()

    def disable_admin_lock(self):
        """Disable admin lock/demo mode for all brands."""
        if self.device_var.get() == "No Device":
            messagebox.showwarning("Warning", "No device selected.")
            return
        self.status_bar.configure(text="Disabling admin lock...")
        self.start_progress()
        threading.Thread(target=self._disable_admin_lock_thread, daemon=True).start()

    def _disable_admin_lock_thread(self):
        """Thread for disabling admin lock/demo mode with brand-specific logic."""
        start_time = time.time()
        try:
            # Detect device brand
            brand = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.manufacturer"]).strip().lower()
            model = self.execute_subprocess(["adb", "shell", "getprop", "ro.product.model"]).strip()
            self.update_output(f"Detected: {brand} {model}\n", append=True)

            commands = []
            if "samsung" in brand:
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.samsung.android.knox.containercore/.KnoxDeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "global", "demo_mode", "0"]
                ]
            elif "xiaomi" in brand or "redmi" in brand:
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.miui.securitycenter/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "demo_mode_enabled", "0"]
                ]
            elif "realme" in brand or "oppo" in brand:
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.oplus.securitycenter/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "oppo_demo_mode", "0"]
                ]
            elif "oneplus" in brand:
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.oneplus.security/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "oneplus_demo_mode", "0"]
                ]
            elif "vivo" in brand:
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.vivo.security/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "vivo_demo_mode", "0"]
                ]
            elif "tecno" in brand or "infinix" in brand:
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.transsion.security/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "system", "transsion_demo_mode", "0"]
                ]
            else:  # Generic fallback
                commands = [
                    ["adb", "shell", "dpm", "remove-device-owner", "com.android.vending/.DeviceAdminReceiver"],
                    ["adb", "shell", "settings", "put", "global", "demo_mode", "0"]
                ]

            for cmd in commands:
                result = self.execute_subprocess(cmd)
                self.update_output(f"{' '.join(cmd)}: {result}\n", append=True)
            self.update_output("Admin lock/demo mode disabled.\n")
            self.logger.info(f"Admin lock disabled for {brand} {model}")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Admin lock disable failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def refresh_devices(self):
        """Refresh device list."""
        self.status_bar.configure(text="Refreshing devices...")
        self.start_progress()
        threading.Thread(target=self._refresh_devices_thread, daemon=True).start()

    def _refresh_devices_thread(self):
        """Thread for refreshing devices."""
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
            self.update_output(f"Devices:\n{result}\n")
        except Exception as e:
            self.update_output(f"Error: {str(e)}\n")
            self.logger.error(f"Device refresh failed: {str(e)}")
        finally:
            end_time = time.time()
            self.update_output(f"Time: {end_time - start_time:.3f}s\n", append=True)
            self.stop_progress()
            self.status_bar.configure(text="Ready")

    def show_about(self):
        """Show about info."""
        messagebox.showinfo(
            "About",
            f"Professional Android Tool v2.5\nBy Shamim\nWebsite: shamimhossain.com.bd\nPlatform: {platform.system()} {platform.release()}\nPython: {sys.version.split()[0]}\nDate: {time.strftime('%Y-%m-%d %H:%M:%S')}"
        )

if __name__ == "__main__":
    root = ctk.CTk()
    app = ADBFastbootTool(root)
    root.mainloop()