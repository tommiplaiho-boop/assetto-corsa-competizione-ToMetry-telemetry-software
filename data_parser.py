import os
import glob
import re
import pandas as pd
import numpy as np
from scipy.integrate import cumulative_trapezoid

# Import advanced physics module
import advanced_math

def scan_default_folder():
    user_profile = os.environ.get('USERPROFILE', '')
    ld_dir = os.path.join(user_profile, 'Documents', 'Assetto Corsa Competizione', 'MoTeC')
    files = []
    if os.path.exists(ld_dir):
        files.extend(glob.glob(os.path.join(ld_dir, '*.csv')))
    files.extend(glob.glob('*.csv'))
    files.sort(key=os.path.getmtime, reverse=True)
    return list(dict.fromkeys(files))[:15]

def load_telemetry_file(filepath, static_front_rh=60.0, static_rear_rh=79.0):
    try:
        df_raw = pd.read_csv(filepath, sep=';').fillna(0)
        total_rows = len(df_raw)
        max_duration = total_rows / 100.0 
        master_time = np.arange(0, max_duration, 0.01)
        
        def get_channel(clean_name):
            target_col = next((c for c in df_raw.columns if re.sub(r'\s*\(\d+Hz\)', '', str(c)).strip().upper() == clean_name), None)
            if target_col is None: return np.zeros_like(master_time)
            match = re.search(r'\((\d+)Hz\)', str(target_col))
            freq = int(match.group(1)) if match else 100
            vals = pd.to_numeric(df_raw[target_col], errors='coerce').fillna(0).to_numpy()
            t_orig = np.arange(len(vals)) / freq
            return np.interp(master_time, t_orig, vals)

        data = {}
        
        # 1. DRIVER INPUTS AND GPS
        data["throttle"] = get_channel("THROTTLE")
        data["brake"] = get_channel("BRAKE")
        
        raw_steer = get_channel("STEERANGLE")
        if np.max(np.abs(raw_steer)) > 15.0:
            data["steer"] = raw_steer * -1
        else:
            data["steer"] = raw_steer * (180.0 / np.pi) * -1
            
        data["speed"] = get_channel("SPEED")
        speed_ms = data["speed"] / 3.6
        dist_raw = cumulative_trapezoid(speed_ms, master_time, initial=0)
        
        data["g_lat"] = get_channel("G_LAT")
        data["g_lon"] = get_channel("G_LON")
        
        # 2. CHASSIS AND AERODYNAMICS
        for corner in ["LF", "RF", "LR", "RR"]:
            data[f"sus_{corner.lower()}"] = get_channel(f"SUS_TRAVEL_{corner}")
            data[f"damper_vel_{corner.lower()}"] = np.gradient(data[f"sus_{corner.lower()}"], master_time)
            
        data["sus_travel_f"] = (data["sus_lf"] + data["sus_rf"]) / 2
        data["sus_travel_r"] = (data["sus_lr"] + data["sus_rr"]) / 2
        
        data["dyn_ride_height_f"] = static_front_rh - data["sus_travel_f"]
        data["dyn_ride_height_r"] = static_rear_rh - data["sus_travel_r"]
        data["dyn_rake"] = data["dyn_ride_height_r"] - data["dyn_ride_height_f"]
        
        # 3. TIRES AND BRAKES
        for corner in ["LF", "RF", "LR", "RR"]:
            data[f"press_{corner.lower()}"] = get_channel(f"TYRE_PRESS_{corner}")
            data[f"brake_temp_{corner.lower()}"] = get_channel(f"BRAKE_TEMP_{corner}")

        # 4. WHEEL SLIP AND TC
        ws_lf = get_channel("WHEEL_SPEED_LF")
        ws_rf = get_channel("WHEEL_SPEED_RF")
        ws_lr = get_channel("WHEEL_SPEED_LR")
        ws_rr = get_channel("WHEEL_SPEED_RR")
        
        data["slip_rear"] = ((ws_lr + ws_rr) / 2.0) - ((ws_lf + ws_rf) / 2.0)
        
        data["tc"] = get_channel("TC")
        if np.max(data["tc"]) == 0: 
            data["tc"] = get_channel("TC_ACTIVE")

        # 5. SMART LAP SELECTION (Automatically picks the fastest lap of the session)
        start_idx, end_idx = 0, len(master_time)
        beacon_cols = [c for c in df_raw.columns if "LAP_BEACON" in c.upper()]
        if beacon_cols:
            beacon = get_channel("LAP_BEACON")
            high_indices = np.where(beacon > 0.5)[0]
            
            beacons_clean = []
            for idx in high_indices:
                if not beacons_clean or (idx - beacons_clean[-1] > 1000): 
                    beacons_clean.append(idx)
                    
            if len(beacons_clean) >= 2:
                best_lap_time = float('inf')
                for i in range(len(beacons_clean) - 1):
                    lap_start = beacons_clean[i]
                    lap_end = beacons_clean[i+1]
                    lap_time = master_time[lap_end] - master_time[lap_start]
                    
                    if 60.0 < lap_time < best_lap_time:
                        best_lap_time = lap_time
                        start_idx = lap_start
                        end_idx = lap_end

        # 6. APPLYING THE MASK 
        mask = (np.arange(len(master_time)) >= start_idx) & (np.arange(len(master_time)) < end_idx)
        if np.sum(mask) == 0:
            mask = np.ones(len(master_time), dtype=bool)

        keys_to_filter = list(data.keys())
        for k in keys_to_filter:
            data[k] = data[k][mask]
            
        # THIS WAS THE MISSING ROW THAT CAUSED THE ERROR:
        data["distance"] = (dist_raw - dist_raw[start_idx])[mask]
        data["overlap"] = np.minimum(data["throttle"], data["brake"])
        data["time"] = master_time[mask]
        
        # 7. PRO CALCULATIONS (advanced_math)
        data = advanced_math.calculate_advanced_metrics(data)
        
        return data
        
    except Exception as e:
        print(f"Error reading data: {e}")
        return None