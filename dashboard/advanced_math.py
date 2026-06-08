import numpy as np

def calculate_grip_index(data):
    """Calculates the G-G friction circle efficiency index (GCI)."""
    g_lat = np.nan_to_num(data["g_lat"])
    g_lon = np.nan_to_num(data["g_lon"])
    
    # Calculate vector magnitude: sqrt(lat^2 + lon^2)
    vector_magnitude = np.sqrt(g_lat**2 + g_lon**2)
    
    # Take the 95th percentile (removes noise/errors)
    gci = np.percentile(vector_magnitude, 95)
    return gci

def calculate_advanced_metrics(data):
    """
    Calculates higher level metrics (G-G, Histograms, Understeer, Braking efficiency).
    """
    if not data:
        return None

    # 1. G-G FRICTION CIRCLE
    data["g_lat"] = np.nan_to_num(data["g_lat"])
    data["g_lon"] = np.nan_to_num(data["g_lon"])

    # 2. DAMPER HISTOGRAMS
    bins = [-150, -100, -50, -20, 0, 20, 50, 100, 150]
    data["hist_bins"] = ["-150", "-100", "-50", "-20", "0", "20", "50", "100", "+150"]
    for corner in ["lf", "rf", "lr", "rr"]:
        vel = data[f"damper_vel_{corner}"]
        hist, _ = np.histogram(vel, bins=bins)
        data[f"damper_hist_{corner}"] = (hist / max(1, len(vel))) * 100

    # 3. UNDERSTEER / OVERSTEER
    speed_ms = data["speed"] / 3.6
    steer = np.abs(data["steer"])
    g_lat = np.abs(data["g_lat"])
    
    # Rough GT3 car steering ratio: ~25 degrees of steering produces 1G lateral force with optimal grip.
    scaling_factor = 25.0 
    
    # Only corners are considered (speed over 36 km/h, steering turned over 5 degrees)
    mask_cornering = (speed_ms > 10) & (steer > 5)
    
    delta = steer - (g_lat * scaling_factor)
    
    # If the steering is turned a lot, but G-force doesn't increase = Understeer (Pushing)
    data["understeer"] = np.where((mask_cornering) & (delta > 8), delta, 0)
    # If G-force is high, but steering is barely turned = Oversteer (Rear loose)
    data["oversteer"] = np.where((mask_cornering) & (delta < -8), np.abs(delta), 0)

    # 4. BRAKING EFFICIENCY
    brake = data["brake"]
    g_lon = data["g_lon"]
    mask_brake = brake > 5.0
    efficiency = np.zeros_like(brake)
    
    # Calculate efficiency only when braking
    efficiency[mask_brake] = np.abs(g_lon[mask_brake]) / (brake[mask_brake] / 100.0)
    
    # Clip potential error spikes out for visual reasons
    data["brake_eff"] = np.clip(efficiency, 0, 3.0)

    # 5. GRIP INDEX
    data["grip_index"] = calculate_grip_index(data)

    return data