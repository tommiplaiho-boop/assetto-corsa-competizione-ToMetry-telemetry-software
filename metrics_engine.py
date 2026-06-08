import numpy as np
import scipy.signal as signal
from scipy.signal import find_peaks

def get_top_corners(data, n, steer_limit): 
    steer_abs = np.abs(data["steer"])
    # Use the steer_limit variable as the height value
    peaks, _ = find_peaks(steer_abs, height=steer_limit, distance=300) 
    
    if len(peaks) == 0:
        return []
        
    # Sort corners according to track progression (timestamp)
    sorted_peaks = np.sort(peaks)
    
    # Use n dynamically: if n is greater than the number of corners found,
    # show all that were found.
    limit = min(n, len(sorted_peaks))
    selected_peaks = sorted_peaks[:limit]
    
    corners = []
    for idx in selected_peaks:
        corners.append({
            "speed": data["speed"][idx],
            "time_pct": (idx / len(data["speed"])) * 100
        })
    return corners

def calculate_corner_stats(data, peaks):
    """Calculates metrics only from the corner apexes."""
    corner_speeds = data["speed"][peaks]
    avg_apex_speed = np.mean(corner_speeds)
    return avg_apex_speed

def calculate_lap_metrics(lap_data):
    stats = {}
    
    # 1. TC and basic values
    stats["tc_time"] = np.sum(lap_data["tc"] > 0.1) * 0.01
    stats["gci"] = lap_data["grip_index"]
    
    # 2. CORNER ANALYSIS (Detect steering angle peaks / apexes)
    # height=20: Requires at least a 20-degree steering input
    # distance=300: At least 3 seconds (300 * 0.01s) between corners to filter out erratic signal noise
    steer_abs = np.abs(lap_data["steer"])
    peaks, _ = find_peaks(steer_abs, height=20, distance=300)
    
    if len(peaks) > 0:
        # Calculate speed at each detected corner apex
        corner_speeds = lap_data["speed"][peaks]
        # Use the average apex speed across these corners for comparison
        stats["min_apex_speed"] = np.mean(corner_speeds)
    else:
        # Fallback: If no distinct corners are detected, use the absolute minimum session speed
        stats["min_apex_speed"] = np.min(lap_data["speed"])
        
    # 3. Coast Phase
    coast_mask = (lap_data["throttle"] < 2.0) & (lap_data["brake"] < 1.0) & (lap_data["speed"] > 20.0)
    stats["coast_time"] = np.sum(coast_mask) * 0.01
    
    # 4. Total braking distance (in meters)
    # Calculated by integrating speed (m/s) over time (0.01s per sample) while brake > 5.0
    brake_mask = lap_data["brake"] > 5.0
    if np.any(brake_mask):
        stats["brake_dist"] = np.sum((lap_data["speed"][brake_mask] / 3.6) * 0.01)
    else:
        stats["brake_dist"] = 0
        
    return stats

def compare_laps(act_data, ref_data):
    act_stats = calculate_lap_metrics(act_data)
    ref_stats = calculate_lap_metrics(ref_data)
    
    diff = {
        "gci_delta": act_stats["gci"] - ref_stats["gci"],
        "tc_time_delta": ref_stats["tc_time"] - act_stats["tc_time"],
        "apex_speed_delta": act_stats["min_apex_speed"] - ref_stats["min_apex_speed"],
        "coast_time_delta": ref_stats["coast_time"] - act_stats["coast_time"],
        # Braking distance delta: Positive value = active lap braking distance is shorter (improvement)
        "brake_dist_delta": ref_stats["brake_dist"] - act_stats["brake_dist"]
    }
    
    return diff