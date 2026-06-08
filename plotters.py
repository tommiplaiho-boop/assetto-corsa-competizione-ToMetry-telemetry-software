import numpy as np
import pyqtgraph as pg
from PyQt6.QtCore import Qt

def draw_steer(plot_widget, act, ref=None):
    plot_widget.clear()
    if ref:
        plot_widget.plot(ref["distance"], ref["steer"], pen=pg.mkPen(color='#555555', width=1.5, style=Qt.PenStyle.DashLine), name="Steer (Ref)")
    if act:
        plot_widget.plot(act["distance"], act["steer"], pen=pg.mkPen(color='w', width=2), name="Steer (Act)")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Steering Angle (°)')

def draw_pedals(plot_widget, act, ref=None):
    plot_widget.clear()
    if ref:
        plot_widget.plot(ref["distance"], ref["throttle"], pen=pg.mkPen(color='#3498db50', width=1.5, style=Qt.PenStyle.DashLine), name="Throttle (Ref)")
        plot_widget.plot(ref["distance"], ref["brake"], pen=pg.mkPen(color='#e74c3c50', width=1.5, style=Qt.PenStyle.DashLine), name="Brake (Ref)")
    if act:
        plot_widget.plot(act["distance"], act["throttle"], pen=pg.mkPen(color='c', width=2), name="Throttle (Act)")
        plot_widget.plot(act["distance"], act["brake"], pen=pg.mkPen(color='r', width=2), name="Brake (Act)")
        plot_widget.plot(act["distance"], act["overlap"], fillLevel=0, brush=pg.mkBrush(255, 255, 0, 100), pen=None, name="Overlap")
    plot_widget.setYRange(0, 105, padding=0)

def draw_aero(plot_widget, act, ref=None):
    plot_widget.clear()
    plot_widget.addLine(y=0, pen=pg.mkPen(color='r', width=2, style=Qt.PenStyle.DashLine))
    if ref:
        plot_widget.plot(ref["distance"], ref["dyn_ride_height_f"], pen=pg.mkPen(color='#555555', width=1.5, style=Qt.PenStyle.DashLine))
        plot_widget.plot(ref["distance"], ref["dyn_ride_height_r"], pen=pg.mkPen(color='#777777', width=1.5, style=Qt.PenStyle.DashLine))
    if act:
        plot_widget.plot(act["distance"], act["dyn_ride_height_f"], pen=pg.mkPen(color='c', width=2), name="Front Ride Height")
        plot_widget.plot(act["distance"], act["dyn_ride_height_r"], pen=pg.mkPen(color='m', width=2), name="Rear Ride Height")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Ride Height (mm)')

def draw_pressures(plot_widget, act, p_min, p_max, ref=None):
    plot_widget.clear()
    plot_widget.addLine(y=p_min, pen=pg.mkPen(color='g', width=1, style=Qt.PenStyle.DashLine))
    plot_widget.addLine(y=p_max, pen=pg.mkPen(color='g', width=1, style=Qt.PenStyle.DashLine))
    
    if act:
        plot_widget.plot(act["distance"], act["press_lf"], pen=pg.mkPen(color='#3498db', width=2), name="LF")
        plot_widget.plot(act["distance"], act["press_rf"], pen=pg.mkPen(color='#2ecc71', width=2), name="RF")
        plot_widget.plot(act["distance"], act["press_lr"], pen=pg.mkPen(color='#e74c3c', width=2), name="LR")
        plot_widget.plot(act["distance"], act["press_rr"], pen=pg.mkPen(color='#f1c40f', width=2), name="RR")
    
    margin = 1.5 
    plot_widget.setYRange(p_min - margin, p_max + margin, padding=0)
    
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Pressure (psi)')

def draw_temperatures(plot_widget, act, ref=None):
    plot_widget.clear()
    if act:
        plot_widget.plot(act["distance"], act["brake_temp_lf"], pen=pg.mkPen(color='#3498db', width=2), name="LF")
        plot_widget.plot(act["distance"], act["brake_temp_rf"], pen=pg.mkPen(color='#2ecc71', width=2), name="RF")
        plot_widget.plot(act["distance"], act["brake_temp_lr"], pen=pg.mkPen(color='#e74c3c', width=2), name="LR")
        plot_widget.plot(act["distance"], act["brake_temp_rr"], pen=pg.mkPen(color='#f1c40f', width=2), name="RR")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Temperature (°C)')

def draw_dampers(plot_widget, act, ref=None):
    plot_widget.clear()
    plot_widget.addLine(y=0, pen=pg.mkPen(color='r', width=1, style=Qt.PenStyle.DashLine))
    if act:
        plot_widget.plot(act["distance"], act["damper_vel_lf"], pen=pg.mkPen(color='#3498db', width=1.5), name="LF")
        plot_widget.plot(act["distance"], act["damper_vel_rf"], pen=pg.mkPen(color='#2ecc71', width=1.5), name="RF")
        plot_widget.plot(act["distance"], act["damper_vel_lr"], pen=pg.mkPen(color='#e74c3c', width=1.5), name="LR")
        plot_widget.plot(act["distance"], act["damper_vel_rr"], pen=pg.mkPen(color='#f1c40f', width=1.5), name="RR")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Speed (mm/s)')

def draw_slip(plot_widget, act, ref=None):
    plot_widget.clear()
    if act:
        plot_widget.plot(act["distance"], act["tc"] * 50, fillLevel=0, brush=pg.mkBrush(255, 200, 0, 100), pen=None, name="TC Active")
        plot_widget.plot(act["distance"], act["throttle"] / 2.0, pen=pg.mkPen(color='#555555', width=1.5, style=Qt.PenStyle.DashLine), name="Throttle (scaled)")
        plot_widget.plot(act["distance"], act["slip_rear"], pen=pg.mkPen(color='#e74c3c', width=2), name="Rear Wheel Slip")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Slip Value')

def draw_gg(plot_widget, act, ref=None):
    plot_widget.clear()
    if ref:
        plot_widget.plot(ref["g_lat"], ref["g_lon"], pen=None, symbol='o', symbolSize=3, symbolBrush='#55555530')
    if act:
        plot_widget.plot(act["g_lat"], act["g_lon"], pen=None, symbol='o', symbolSize=3, symbolBrush='#3498db50')
    plot_widget.setLabel('bottom', 'Lateral G')
    plot_widget.setLabel('left', 'Longitudinal G')
    plot_widget.setXRange(-2.5, 2.5)
    plot_widget.setYRange(-2.5, 2.5)

def draw_balance(plot_widget, act, ref=None):
    plot_widget.clear()
    if act:
        plot_widget.plot(act["distance"], act["understeer"], fillLevel=0, brush=pg.mkBrush(52, 152, 219, 150), pen=None, name="Understeer")
        plot_widget.plot(act["distance"], act["oversteer"], fillLevel=0, brush=pg.mkBrush(231, 76, 60, 150), pen=None, name="Oversteer")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')
    plot_widget.setLabel('left', 'Grip Delta')

def draw_braking_eff(plot_widget, act, ref=None):
    plot_widget.clear()
    if act:
        plot_widget.plot(act["distance"], act["brake"], pen=pg.mkPen(color='#555555', width=1, style=Qt.PenStyle.DashLine), name="Brake %")
        plot_widget.plot(act["distance"], act["brake_eff"] * 50, pen=pg.mkPen(color='#9b59b6', width=2), name="G per 1% pressure (x50)")
    plot_widget.enableAutoRange(axis=pg.ViewBox.YAxis)
    plot_widget.setLabel('bottom', 'Distance (m)')

def draw_histograms(layout_widget, act):
    layout_widget.clear()
    if not act: return
    x = np.arange(len(act["hist_bins"]) - 1)
    corners = [("LF", '#3498db'), ("RF", '#2ecc71'), ("LR", '#e74c3c'), ("RR", '#f1c40f')]
    for idx, (c_name, color) in enumerate(corners):
        p = layout_widget.addPlot(title=f"{c_name}")
        bg = pg.BarGraphItem(x=x, height=act[f"damper_hist_{c_name.lower()}"], width=0.6, brush=color)
        p.addItem(bg)
        p.setLabel('bottom', 'Speed (mm/s)')
        p.setLabel('left', 'Percentage %')
        p.setYRange(0, 40)
        if idx == 1: layout_widget.nextRow()

def draw_trail_braking(layout_widget, act):
    layout_widget.clear()
    if act is None: 
        print("DEBUG: act data is None")
        return
        
    speed, brake, steer = act["speed"], act["brake"], np.abs(act["steer"])
    
    # RELAXED FILTERING:
    # Check that speed > 10 (was 30) and brake > 0.5 (was 2.0)
    is_braking = (speed > 10) & (brake > 0.5)
    
    braking_events = []
    in_event = False
    current_event = {"steer": [], "brake": [], "start_dist": 0}
    
    for i in range(len(is_braking)):
        if is_braking[i]:
            if not in_event:
                in_event = True
                current_event = {"steer": [], "brake": [], "start_dist": act["distance"][i]}
            current_event["steer"].append(steer[i])
            current_event["brake"].append(brake[i])
        elif in_event:
            in_event = False
            # RELAXED LENGTH: Require at least 5 data points (was 10)
            if len(current_event["brake"]) > 5: 
                braking_events.append(current_event)
                
    if in_event and len(current_event["brake"]) > 5: 
        braking_events.append(current_event)

    print(f"DEBUG: Trail braking - events found: {len(braking_events)}")

    if len(braking_events) == 0:
        return # No events to plot

    max_steer_expected = 90.0
    ideal_x = np.linspace(0, max_steer_expected, 100)
    ideal_y = 100 * np.sqrt(np.clip(1 - (ideal_x / max_steer_expected)**2, 0, 1))
    colors = ['#e6194B', '#3cb44b', '#ffe119', '#4363d8', '#f58231']
    
    for idx, event in enumerate(braking_events):
        p = layout_widget.addPlot(title=f"T{idx + 1} @ {event['start_dist']:.0f}m")
        p.setXRange(0, 45); p.setYRange(0, 105) # Adjusted X-range (45 degrees is often enough)
        p.showGrid(x=True, y=True, alpha=0.3)
        p.plot(ideal_x, ideal_y, pen=pg.mkPen(color='#555555', width=1.5, style=Qt.PenStyle.DashLine))
        p.plot(event["steer"], event["brake"], pen=pg.mkPen(color=colors[idx % len(colors)], width=2))
        if (idx + 1) % 5 == 0: layout_widget.nextRow()