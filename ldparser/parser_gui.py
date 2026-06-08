import sys
import os
import glob
import csv
import xml.etree.ElementTree as ET
import traceback
from itertools import zip_longest
from tkinter import filedialog

import customtkinter as ctk
from ldparser import ldData

# Set appearance and theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class TelemetryParserApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window configuration
        self.title("ACC TELEMETRY PARSER v1.2 - AI Edition")
        self.geometry("900x500")
        
        # Grid layout configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # BUILD PANELS
        self.frame_laps = ctk.CTkFrame(self)
        self.frame_laps.grid(row=0, column=0, rowspan=2, padx=10, pady=10, sticky="nsew")
        self.build_lap_selection()

        self.frame_history = ctk.CTkFrame(self)
        self.frame_history.grid(row=0, column=1, rowspan=2, padx=10, pady=10, sticky="nsew")
        self.build_history_and_controls()

        # Initializations
        self.lap_files = []
        self.scan_default_motec_folder()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self):
        self.quit()
        self.destroy()
        sys.exit(0)

    # --- HELPER METHODS ---
    def _get_lap_times(self, filepath):
        """Reads ACC .ldx file and returns lap markers (in seconds)."""
        ldx_path = filepath + "x" 
        lap_times = [0.0] 
        if os.path.exists(ldx_path):
            try:
                tree = ET.parse(ldx_path)
                for elem in tree.iter():
                    if 'marker' in elem.tag.lower():
                        cls = elem.get('ClassName') or elem.get('className')
                        if cls in ['BCN', 'LapMarker']:
                            time_val = elem.get('Time') or elem.get('time')
                            if time_val is not None:
                                lap_times.append(float(time_val) / 1000000.0)
            except Exception as e:
                print(f"Failed to read LDX file: {e}")
        return sorted(list(set(lap_times)))

    # --- UI CONSTRUCTION ---
    def build_lap_selection(self):
        title = ctk.CTkLabel(self.frame_laps, text="1. LAP SELECTION", font=ctk.CTkFont(size=14, weight="bold"))
        title.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.lap_checkboxes = []
        for i in range(1, 11):
            chk = ctk.CTkCheckBox(self.frame_laps, text=f"Lap {i}  --  Waiting for data...")
            chk.grid(row=i, column=0, padx=10, pady=5, sticky="w")
            self.lap_checkboxes.append(chk)

    def build_history_and_controls(self):
        title = ctk.CTkLabel(self.frame_history, text="2. ACTIONS & STATUS", font=ctk.CTkFont(size=14, weight="bold"))
        title.pack(anchor="w", padx=10, pady=10)

        # MANUAL FOLDER SELECTION BUTTON
        btn_choose_folder = ctk.CTkButton(self.frame_history, text="CHOOSE MOTEC FOLDER",
                                        font=ctk.CTkFont(size=14, weight="bold"), height=40,
                                        fg_color="#2980b9", hover_color="#3498db",
                                        command=self.choose_motec_folder)
        btn_choose_folder.pack(side="top", fill="x", padx=20, pady=(10, 5))

        # MAIN EXPORT BUTTON
        btn_csv_export = ctk.CTkButton(self.frame_history, text="EXPORT CSV", 
                                       font=ctk.CTkFont(size=16, weight="bold"), height=50,
                                       fg_color="#27ae60", hover_color="#2ecc71",
                                       command=self.open_csv_exporter)
        btn_csv_export.pack(side="top", fill="x", padx=20, pady=(5, 20))

        self.history_label = ctk.CTkLabel(self.frame_history, text="Waiting for action...", text_color="gray")
        self.history_label.pack(anchor="w", padx=10)

    # --- FUNCTIONALITIES ---
    def choose_motec_folder(self):
        """Allows manual selection of a directory containing MoTeC .ld files."""
        target_dir = filedialog.askdirectory(title="Select Folder with MoTeC Files")
        if target_dir:
            self.load_files_from_directory(target_dir)

    def scan_default_motec_folder(self):
        """Attempts to scan the default ACC MoTeC folder on startup."""
        user_profile = os.environ.get('USERPROFILE')
        if not user_profile:
            self.update_lap_list(["Error: User profile not found."])
            return

        ld_dir = os.path.join(user_profile, 'Documents', 'Assetto Corsa Competizione', 'MoTeC')
        if os.path.exists(ld_dir):
            self.load_files_from_directory(ld_dir)
        else:
            self.update_lap_list(["Standby: No MoTeC folder found (Click CHOOSE FOLDER)"])

    def load_files_from_directory(self, directory):
        """Scans a directory for .ld files, sorts by time, and updates the UI."""
        ld_files = glob.glob(os.path.join(directory, '*.ld'))
        ld_files.sort(key=os.path.getmtime, reverse=True)

        if not ld_files:
            self.lap_files = []
            self.update_lap_list(["No .ld files found in selected folder."])
            self.history_label.configure(text="Folder contains no data", text_color="#e74c3c")
            return

        self.lap_files = []
        session_laps = []
        for i, f in enumerate(ld_files[:10]):
            fname = os.path.basename(f)
            session_laps.append(f"Lap {i+1}: {fname}")
            self.lap_files.append(f)
            
        self.update_lap_list(session_laps)
        folder_name = os.path.basename(directory) if os.path.basename(directory) else directory
        self.history_label.configure(text=f"Loaded from folder: {folder_name}", text_color="#2ecc71")

    def update_lap_list(self, lap_texts):
        for i, chk in enumerate(self.lap_checkboxes):
            if i < len(lap_texts):
                chk.configure(text=lap_texts[i], state="normal")
            else:
                chk.configure(text="- Empty Slot -", state="disabled")
                chk.deselect()

    # --- CSV EXPORTER GUI & LOGIC ---
    def open_csv_exporter(self):
        selected_file = None
        for i, chk in enumerate(self.lap_checkboxes):
            if chk.get() == 1 and i < len(self.lap_files):
                selected_file = self.lap_files[i]
                break
                
        if not selected_file:
            self.history_label.configure(text="Error: Select a file from the list!", text_color="#e74c3c")
            return

        # Fetch channels from file
        try:
            ld = ldData.fromfile(selected_file)
            channel_names = sorted([ch.name for ch in ld.channs])
        except Exception as e:
            self.history_label.configure(text="Error reading data file.", text_color="#e74c3c")
            print(f"Error reading data: {e}")
            return

        # Create export window
        export_win = ctk.CTkToplevel(self)
        export_win.title("Export Options")
        export_win.geometry("500x700")
        export_win.grab_set()

        ctk.CTkLabel(export_win, text="Select Channels to Export", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))

        # Select All / Deselect All Buttons
        btn_frame = ctk.CTkFrame(export_win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=5)

        self.channel_vars = {}

        def select_all():
            for var in self.channel_vars.values():
                var.set(1)

        def deselect_all():
            for var in self.channel_vars.values():
                var.set(0)

        ctk.CTkButton(btn_frame, text="Select All", width=120, command=select_all).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Deselect All", width=120, command=deselect_all).pack(side="left", padx=5)

        scroll_frame = ctk.CTkScrollableFrame(export_win)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Categorize channels
        groups = {
            "Driver Inputs": ["SPEED", "BRAKE", "THROTTLE", "STEER", "GEAR", "RPM", "CLUTCH"],
            "Suspension & Ride": ["SUS_TRAVEL", "BUMPSTOP", "RIDE"],
            "Tyres & Brakes": ["TYRE", "BRAKE_TEMP", "WHEEL"],
            "G-Forces & Dynamics": ["G_LAT", "G_LON", "ROT", "PITCH", "ROLL", "YAW"],
            "Electronics & Engine": ["TC", "ABS", "EN_"]
        }
        
        categorized_channels = {k: [] for k in groups.keys()}
        categorized_channels["Other"] = []
        
        for name in channel_names:
            placed = False
            for group, keywords in groups.items():
                if any(kw in name.upper() for kw in keywords):
                    categorized_channels[group].append(name)
                    placed = True
                    break
            if not placed:
                categorized_channels["Other"].append(name)

        # Pre-selected core channels
        recommended = ["SPEED", "BRAKE", "THROTTLE", "STEERANGLE", "GEAR", "RPMS", "TC", "ABS", "G_LAT", "G_LON"]

        # Populate UI with grouped checkboxes
        for group_name, ch_list in categorized_channels.items():
            if not ch_list: continue
            
            lbl = ctk.CTkLabel(scroll_frame, text=group_name.upper(), font=ctk.CTkFont(weight="bold", size=13), text_color="#3498db")
            lbl.pack(anchor="w", pady=(15, 5), padx=5)
            
            for name in ch_list:
                var = ctk.IntVar(value=1 if name in recommended else 0)
                chk = ctk.CTkCheckBox(scroll_frame, text=name, variable=var, checkbox_height=20, checkbox_width=20)
                chk.pack(anchor="w", padx=15, pady=2)
                self.channel_vars[name] = var

        def execute_export():
            selected_channels = [name for name, var in self.channel_vars.items() if var.get() == 1]
            if not selected_channels: 
                self.history_label.configure(text="No channels selected!", text_color="#e74c3c")
                return
            
            save_path = filedialog.asksaveasfilename(
                defaultextension=".csv", 
                initialfile="acc_telemetry_export.csv",
                title="Save CSV",
                filetypes=[("CSV files", "*.csv")])
                
            if not save_path: return
            
            self.history_label.configure(text="Processing data...", text_color="white")
            self.update()
            
            try:
                lap_times = self._get_lap_times(selected_file)
                best_duration = float('inf')
                best_start, best_end = 0, float('inf')
                
                if len(lap_times) > 1:
                    for i in range(len(lap_times) - 1):
                        dur = lap_times[i+1] - lap_times[i]
                        if 60 < dur < best_duration:
                            best_duration = dur
                            best_start = lap_times[i]
                            best_end = lap_times[i+1]

                export_data = []
                headers = []
                
                for ch in ld.channs:
                    if ch.name in selected_channels:
                        start_idx = int(best_start * ch.freq)
                        end_idx = int(best_end * ch.freq) if best_end != float('inf') else len(ch.data)
                        
                        lap_data = ch.data[start_idx:end_idx]
                        export_data.append(lap_data)
                        headers.append(f"{ch.name} ({ch.freq}Hz)")

                with open(save_path, mode='w', newline='') as file:
                    writer = csv.writer(file, delimiter=';')
                    writer.writerow(headers)
                    for row in zip_longest(*export_data, fillvalue=''):
                        writer.writerow(row)
                        
                self.history_label.configure(text="CSV saved successfully!", text_color="#2ecc71")
                export_win.destroy()
                
            except Exception as e:
                print("\n!!! ERROR IN CSV EXPORT !!!")
                traceback.print_exc()
                self.history_label.configure(text="Export error (see console)", text_color="#e74c3c")

        btn_run = ctk.CTkButton(export_win, text="SAVE CSV", font=ctk.CTkFont(weight="bold"), height=40, command=execute_export, fg_color="#27ae60", hover_color="#2ecc71")
        btn_run.pack(pady=20)


if __name__ == "__main__":
    app = TelemetryParserApp()
    app.mainloop()