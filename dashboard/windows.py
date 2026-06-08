import pyqtgraph as pg
from PyQt6.QtWidgets import QMainWindow, QFileDialog
import os

active_windows = []

class MagneticWindow(QMainWindow):
    def __init__(self, base_title, role="", width=800, height=300):
        super().__init__()
        self.base_title = base_title
        self.role = role
        self.update_title("Not loaded")
        self.resize(width, height)
        self.snap_distance = 30
        active_windows.append(self)
        
        if "Trail" in base_title or "Histogram" in base_title:
            self.layout_widget = pg.GraphicsLayoutWidget()
            self.setCentralWidget(self.layout_widget)
            self.layout_widget.setBackground('#1e1e1e')
            self.is_layout = True
        else:
            self.plot_widget = pg.PlotWidget()
            self.setCentralWidget(self.plot_widget)
            self.plot_widget.setBackground('#1e1e1e')
            self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
            if "Friction Circle" not in base_title:
                self.plot_widget.addLegend()
            self.is_layout = False

    def update_title(self, filename):
        role_str = f" ({self.role})" if self.role else ""
        self.setWindowTitle(f"{self.base_title}{role_str} - {filename}")

    def moveEvent(self, event):
        if not event.oldPos().isNull():
            my_rect = self.frameGeometry()
            new_x, new_y = my_rect.x(), my_rect.y()
            snapped = False
            for win in active_windows:
                if win is self or not win.isVisible(): continue
                other_rect = win.frameGeometry()
                if abs(my_rect.left() - other_rect.left()) < self.snap_distance:
                    new_x, snapped = other_rect.left(), True
                if abs(my_rect.top() - other_rect.bottom()) < self.snap_distance:
                    new_y, snapped = other_rect.bottom(), True
                elif abs(my_rect.bottom() - other_rect.top()) < self.snap_distance:
                    new_y, snapped = other_rect.top() - my_rect.height(), True
            if snapped: self.move(new_x, new_y)
        super().moveEvent(event)

    def closeEvent(self, event):
        if self in active_windows: active_windows.remove(self)
        super().closeEvent(event)

    def export_image_for_ai(self, full_path):
        # Select the correct widget (check if you have the attribute self.is_layout or similar)
        # If you use a different name for the widget, fix it here (e.g., self.plot_widget or self.layout_widget)
        target_widget = self.layout_widget if hasattr(self, 'is_layout') and self.is_layout else self.plot_widget
        
        # Take a screenshot and save it directly to the path
        pixmap = target_widget.grab()
        pixmap.save(full_path, "PNG")


class LapWindowGroup:
    """Bundles and manages all telemetry windows for a single lap."""
    def __init__(self, role):
        self.role = role
        
        self.win_pedals = MagneticWindow("Pedal Overlap", role)
        self.win_pedals.plot_widget.setYRange(0, 105, padding=0)
        
        self.win_steer = MagneticWindow("Steering Angle", role)
        self.win_aero = MagneticWindow("Aerodynamics & Ride Height", role)
        self.win_press = MagneticWindow("Tire Pressures", role)
        self.win_temp = MagneticWindow("Brake Temperatures", role)
        self.win_damper = MagneticWindow("Damper Speed", role)
        self.win_slip = MagneticWindow("Traction Control & Slip", role)
        self.win_gg = MagneticWindow("G-G Friction Circle", role, 500, 500)
        self.win_balance = MagneticWindow("Understeer & Oversteer", role)
        self.win_beff = MagneticWindow("Braking Efficiency", role)
        self.win_hist = MagneticWindow("Damper Histogram", role, 1000, 400)
        self.win_trail = MagneticWindow("Trail Braking Analysis", role, 1200, 600)

    def update_filenames(self, filepath):
        fname = os.path.basename(filepath) if filepath else "Not loaded"
        self.win_pedals.update_title(fname)
        self.win_steer.update_title(fname)
        self.win_aero.update_title(fname)
        self.win_press.update_title(fname)
        self.win_temp.update_title(fname)
        self.win_damper.update_title(fname)
        self.win_slip.update_title(fname)
        self.win_gg.update_title(fname)
        self.win_balance.update_title(fname)
        self.win_beff.update_title(fname)
        self.win_hist.update_title(fname)
        self.win_trail.update_title(fname)

    def clear_all(self):
        self.win_pedals.plot_widget.clear()
        self.win_steer.plot_widget.clear()
        self.win_aero.plot_widget.clear()
        self.win_press.plot_widget.clear()
        self.win_temp.plot_widget.clear()
        self.win_damper.plot_widget.clear()
        self.win_slip.plot_widget.clear()
        self.win_gg.plot_widget.clear()
        self.win_balance.plot_widget.clear()
        self.win_beff.plot_widget.clear()
        self.win_hist.layout_widget.clear()
        self.win_trail.layout_widget.clear()

    def show_all(self):
        self.win_pedals.show()
        self.win_steer.show()
        self.win_aero.show()
        self.win_press.show()
        self.win_temp.show()
        self.win_damper.show()
        self.win_slip.show()
        self.win_gg.show()
        self.win_balance.show()
        self.win_beff.show()
        self.win_hist.show()
        self.win_trail.show()

    def reset_views(self):
        """Restores all plots to their original centered AutoRange view."""
        # Individual plot_widget windows
        for win in [self.win_pedals, self.win_steer, self.win_aero, 
                    self.win_press, self.win_temp, self.win_damper, 
                    self.win_slip, self.win_gg, self.win_balance, 
                    self.win_beff]:
            win.plot_widget.autoRange()
            
        # Layout_widget windows, which can have multiple sub-plots (e.g., Trail Braking)
        for win in [self.win_hist, self.win_trail]:
            if win.layout_widget.scene():
                for item in win.layout_widget.scene().items():
                    if isinstance(item, pg.ViewBox):
                        item.autoRange()