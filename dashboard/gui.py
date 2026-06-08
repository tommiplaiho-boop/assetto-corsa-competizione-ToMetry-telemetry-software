import os
import numpy as np
import pyqtgraph as pg
from PyQt6.QtGui import QColor, QPixmap, QIcon, QFont, QShortcut, QKeySequence
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QPushButton, 
                             QLabel, QFileDialog, QHBoxLayout,
                             QFrame, QFormLayout, QApplication, QDoubleSpinBox, 
                             QTableWidget, QTableWidgetItem, QSpinBox, QMessageBox,
                             QListWidget, QListWidgetItem, QSplitter)

# ENABLE BOX ZOOM
pg.setConfigOption('leftButtonPan', False)

from data_parser import load_telemetry_file
from windows import LapWindowGroup, active_windows
import plotters
import metrics_engine

class ToMetryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ToMetry Dashboard v3.7 (Two Thumbnail Columns)")
        self.resize(1200, 750)
        
        self.act_filepath = None
        self.ref_filepath = None
        
        # --- 1. WIDGET INITIALIZATION ---
        self.spin_rh_f = QDoubleSpinBox(); self.spin_rh_f.setRange(20, 150); self.spin_rh_f.setValue(60.0); self.spin_rh_f.setSuffix(" mm")
        self.spin_rh_r = QDoubleSpinBox(); self.spin_rh_r.setRange(20, 150); self.spin_rh_r.setValue(79.0); self.spin_rh_r.setSuffix(" mm")
        self.spin_p_min = QDoubleSpinBox(); self.spin_p_min.setRange(15, 40); self.spin_p_min.setValue(26.5); self.spin_p_min.setSingleStep(0.1); self.spin_p_min.setSuffix(" psi")
        self.spin_p_max = QDoubleSpinBox(); self.spin_p_max.setRange(15, 40); self.spin_p_max.setValue(27.0); self.spin_p_max.setSingleStep(0.1); self.spin_p_max.setSuffix(" psi")
        self.spin_corner_count = QSpinBox(); self.spin_corner_count.setRange(1, 99); self.spin_corner_count.setValue(10)
        self.spin_steer_limit = QDoubleSpinBox(); self.spin_steer_limit.setRange(5, 45); self.spin_steer_limit.setValue(20.0); self.spin_steer_limit.setSuffix(" degrees")
        
        self.lbl_overlap_time = QLabel("0.00 s")
        self.lbl_delta_gci = QLabel("GCI: 0.00 G")
        self.lbl_delta_tc = QLabel("TC: 0.00 s")
        self.lbl_delta_apex = QLabel("Apex: 0.00 km/h")
        self.lbl_delta_coast = QLabel("Coast: 0.00 s")
        self.lbl_delta_brake = QLabel("Brake: 0.00 m")
        
        self.corner_table = QTableWidget(10, 2)
        self.corner_table.setHorizontalHeaderLabels(["Corner (%)", "Apex Speed"])
        
        # --- 2. STYLES ---
        self.setStyleSheet("""
            QMainWindow { background-color: #1a1c22; }
            QLabel { color: #f5f6fa; font-family: 'JetBrains Mono', 'Consolas', monospace; }
            QPushButton { background-color: #33353b; color: white; padding: 8px; border-radius: 4px; font-weight: bold; border: 1px solid #444; }
            QPushButton:hover { background-color: #4a4d55; }
            QPushButton#ai_btn { background-color: #ff9f43; color: #1a1c22; }
            QPushButton#ai_btn:hover { background-color: #ffb167; }
            QFrame#metrics, QFrame#settings { background-color: #22242a; border: 1px solid #444; border-radius: 5px; margin-bottom: 5px; padding: 5px; }
            
            /* FIX HERE: Force minimum heights and widths for arrow buttons */
            QDoubleSpinBox, QSpinBox { background-color: #33353b; color: white; border: 1px solid #555; border-radius: 3px; padding: 2px; min-height: 24px; }
            QDoubleSpinBox::up-button, QSpinBox::up-button { min-height: 12px; width: 16px; }
            QDoubleSpinBox::down-button, QSpinBox::down-button { min-height: 12px; width: 16px; }
            
            QTableWidget { background-color: #33353b; color: white; border: 1px solid #555; padding: 3px; border-radius: 3px; }
            QHeaderView::section { background-color: #22242a; color: #f5f6fa; padding: 4px; border: 1px solid #444; }
            QListWidget { background-color: #22242a; border: 1px solid #444; color: white; }
            QSplitter::handle { background-color: #444; margin: 2px; border-radius: 2px; }
            QSplitter::handle:horizontal { width: 4px; }
            QSplitter::handle:vertical { height: 4px; }
        """)
        
        # --- 3. MAIN LAYOUT AND SPLITTERS ---
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left side vertical splitter (stretchable settings and tables)
        left_splitter = QSplitter(Qt.Orientation.Vertical)
        
        # SECTION 1: Top controls
        top_widget = QWidget()
        top_layout = QVBoxLayout(top_widget)
        top_layout.setContentsMargins(0, 0, 0, 0)
        
        if os.path.exists("logo.png"):
            logo_label = QLabel()
            pixmap = QPixmap("logo.png").scaled(200, 60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            top_layout.addWidget(logo_label)
        else:
            title_label = QLabel("ToMetry")
            title_label.setFont(QFont("JetBrains Mono", 24, QFont.Weight.Bold))
            title_label.setStyleSheet("color: #ff9f43; margin-bottom: 10px;")
            title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            top_layout.addWidget(title_label)
        
        btn_layout = QHBoxLayout()
        self.btn_load_act = QPushButton("Load Active (Act)")
        self.btn_load_act.setStyleSheet("background-color: #2980b9; border: none;")
        self.btn_load_act.clicked.connect(lambda: self.browse_file('act'))
        btn_layout.addWidget(self.btn_load_act)
        
        self.btn_load_ref = QPushButton("Load Reference (Ref)")
        self.btn_load_ref.setStyleSheet("background-color: #7f8c8d; border: none;")
        self.btn_load_ref.clicked.connect(lambda: self.browse_file('ref'))
        btn_layout.addWidget(self.btn_load_ref)
        top_layout.addLayout(btn_layout)
        
        self.lbl_act = QLabel("Act: None")
        self.lbl_act.setStyleSheet("color: #3498db; font-size: 11px;")
        top_layout.addWidget(self.lbl_act)
        
        self.lbl_ref = QLabel("Ref: None")
        self.lbl_ref.setStyleSheet("color: #95a5a6; font-size: 11px;")
        top_layout.addWidget(self.lbl_ref)
        
        self.frame_settings = QFrame()
        self.frame_settings.setObjectName("settings")
        settings_layout = QFormLayout()
        settings_title = QLabel("Car Setup")
        settings_title.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        settings_title.setStyleSheet("color: #ff9f43;")
        settings_layout.addRow(settings_title)
        settings_layout.addRow("Front Ride Height:", self.spin_rh_f)
        settings_layout.addRow("Rear Ride Height:", self.spin_rh_r)
        settings_layout.addRow("Tire Pressure (Min):", self.spin_p_min)
        settings_layout.addRow("Tire Pressure (Max):", self.spin_p_max)
        settings_layout.addRow("Analyze corners (n):", self.spin_corner_count)
        settings_layout.addRow("Steer limit:", self.spin_steer_limit)
        
        self.btn_apply = QPushButton("Update All Plots")
        self.btn_apply.clicked.connect(self.refresh_plots)
        self.btn_apply.setStyleSheet("background-color: #27ae60; border: none;")
        settings_layout.addRow(self.btn_apply)
        self.frame_settings.setLayout(settings_layout)
        top_layout.addWidget(self.frame_settings)
        
        # SECTION 2: Middle table
        mid_widget = QWidget()
        mid_layout = QVBoxLayout(mid_widget)
        mid_layout.setContentsMargins(0, 0, 0, 0)
        mid_layout.addWidget(QLabel("Tightest corners:"))
        mid_layout.addWidget(self.corner_table)
        
        # SECTION 3: Bottom metrics
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        
        self.frame_metrics = QFrame()
        self.frame_metrics.setObjectName("metrics")
        form_layout = QFormLayout()
        metrics_title_label = QLabel("Active Lap Data")
        metrics_title_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        metrics_title_label.setStyleSheet("color: #3498db;")
        form_layout.addRow(metrics_title_label)
        self.lbl_overlap_time.setStyleSheet("color: #e74c3c; font-weight: bold;")
        form_layout.addRow("Pedal Overlap:", self.lbl_overlap_time)
        self.frame_metrics.setLayout(form_layout)
        bottom_layout.addWidget(self.frame_metrics)

        self.frame_compare = QFrame()
        self.frame_compare.setObjectName("metrics")
        compare_layout = QFormLayout()
        comp_title = QLabel("Comparison (Act vs Ref)")
        comp_title.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        comp_title.setStyleSheet("color: #ff9f43;")
        compare_layout.addRow(comp_title)
        compare_layout.addRow("Grip (GCI):", self.lbl_delta_gci)
        compare_layout.addRow("TC saving:", self.lbl_delta_tc)
        compare_layout.addRow("Apex Speed:", self.lbl_delta_apex)
        compare_layout.addRow("Coasting:", self.lbl_delta_coast)
        compare_layout.addRow("Braking distance:", self.lbl_delta_brake)
        self.frame_compare.setLayout(compare_layout)
        bottom_layout.addWidget(self.frame_compare)
        
        self.btn_export_ai = QPushButton("📸 Export all views to AI")
        self.btn_export_ai.setObjectName("ai_btn")
        self.btn_export_ai.clicked.connect(self.export_all_to_ai)
        bottom_layout.addWidget(self.btn_export_ai)
        
        left_splitter.addWidget(top_widget)
        left_splitter.addWidget(mid_widget)
        left_splitter.addWidget(bottom_widget)
        left_splitter.setSizes([350, 150, 250])
        
        # --- 4. RIGHT SIDE: TWO THUMBNAIL COLUMNS (Also stretchable) ---
        right_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Column 1: Act
        act_widget = QWidget()
        act_layout = QVBoxLayout(act_widget)
        act_layout.setContentsMargins(0, 0, 0, 0)
        act_lbl = QLabel("Active (Act)")
        act_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        act_lbl.setStyleSheet("color: #3498db; font-weight: bold;")
        self.thumbnail_list_act = QListWidget()
        self.thumbnail_list_act.setViewMode(QListWidget.ViewMode.IconMode)
        self.thumbnail_list_act.setIconSize(QSize(140, 90))
        self.thumbnail_list_act.setMovement(QListWidget.Movement.Static)
        self.thumbnail_list_act.itemClicked.connect(self.activate_window_from_thumbnail)
        act_layout.addWidget(act_lbl)
        act_layout.addWidget(self.thumbnail_list_act)
        
        # Column 2: Ref
        ref_widget = QWidget()
        ref_layout = QVBoxLayout(ref_widget)
        ref_layout.setContentsMargins(0, 0, 0, 0)
        ref_lbl = QLabel("Reference (Ref)")
        ref_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ref_lbl.setStyleSheet("color: #95a5a6; font-weight: bold;")
        self.thumbnail_list_ref = QListWidget()
        self.thumbnail_list_ref.setViewMode(QListWidget.ViewMode.IconMode)
        self.thumbnail_list_ref.setIconSize(QSize(140, 90))
        self.thumbnail_list_ref.setMovement(QListWidget.Movement.Static)
        self.thumbnail_list_ref.itemClicked.connect(self.activate_window_from_thumbnail)
        ref_layout.addWidget(ref_lbl)
        ref_layout.addWidget(self.thumbnail_list_ref)
        
        right_splitter.addWidget(act_widget)
        right_splitter.addWidget(ref_widget)
        
        # Put everything together
        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(right_splitter)
        main_splitter.setSizes([600, 600]) # 50/50 ratio by default
        
        self.setCentralWidget(main_splitter)
        
        # --- 5. WINDOW GROUPS AND LINKS ---
        self.act_group = LapWindowGroup("Act")
        self.ref_group = LapWindowGroup("Ref")
        
        self.shortcut_reset = QShortcut(QKeySequence("Ctrl+0"), self)
        self.shortcut_reset.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_reset.activated.connect(self.reset_all_views)
        
        all_time_plots = [
            self.act_group.win_steer.plot_widget, self.act_group.win_aero.plot_widget,
            self.act_group.win_press.plot_widget, self.act_group.win_temp.plot_widget,
            self.act_group.win_damper.plot_widget, self.act_group.win_slip.plot_widget,
            self.act_group.win_balance.plot_widget, self.act_group.win_beff.plot_widget,
            self.ref_group.win_pedals.plot_widget, self.ref_group.win_steer.plot_widget,
            self.ref_group.win_aero.plot_widget, self.ref_group.win_press.plot_widget,
            self.ref_group.win_temp.plot_widget, self.ref_group.win_damper.plot_widget,
            self.ref_group.win_slip.plot_widget, self.ref_group.win_balance.plot_widget,
            self.ref_group.win_beff.plot_widget
        ]
        for plot in all_time_plots:
            plot.setXLink(self.act_group.win_pedals.plot_widget)

    def browse_file(self, target):
        filepath, _ = QFileDialog.getOpenFileName(self, f"Select {target.upper()} CSV", "", "CSV Files (*.csv)")
        if filepath:
            if target == 'act':
                self.act_filepath = filepath
                self.lbl_act.setText(f"Act: {os.path.basename(filepath)}")
            else:
                self.ref_filepath = filepath
                self.lbl_ref.setText(f"Ref: {os.path.basename(filepath)}")
            self.refresh_plots()

    def reset_all_views(self):
        self.act_group.reset_views()
        self.ref_group.reset_views()

    def refresh_plots(self):
        QApplication.processEvents()
        rh_f, rh_r = self.spin_rh_f.value(), self.spin_rh_r.value()
        p_min, p_max = self.spin_p_min.value(), self.spin_p_max.value()
        n, limit = self.spin_corner_count.value(), self.spin_steer_limit.value()
        
        self.act_group.update_filenames(self.act_filepath)
        self.ref_group.update_filenames(self.ref_filepath)
        self.act_group.clear_all()
        self.ref_group.clear_all()
        
        act_data, ref_data = None, None
        
        # --- ACT LOAD AND PLOT ---
        if self.act_filepath:
            act_data = load_telemetry_file(self.act_filepath, rh_f, rh_r)
            if act_data is not None:
                overlap_mask = (act_data["throttle"] > 1.0) & (act_data["brake"] > 1.0)
                self.lbl_overlap_time.setText(f"{np.sum(overlap_mask) * 0.01:.2f} s")
                
                base_act = os.path.basename(self.act_filepath)
                self.act_group.win_pedals.setWindowTitle(f"Pedals - Act: {base_act}")
                self.act_group.win_steer.setWindowTitle(f"Steer - Act: {base_act}")
                self.act_group.win_aero.setWindowTitle(f"Aero - Act: {base_act}")
                self.act_group.win_press.setWindowTitle(f"Pressures - Act: {base_act}")
                self.act_group.win_temp.setWindowTitle(f"Temperatures - Act: {base_act}")
                self.act_group.win_damper.setWindowTitle(f"Dampers - Act: {base_act}")
                self.act_group.win_slip.setWindowTitle(f"Slip - Act: {base_act}")
                self.act_group.win_gg.setWindowTitle(f"GG - Act: {base_act}")
                self.act_group.win_balance.setWindowTitle(f"Balance - Act: {base_act}")
                self.act_group.win_beff.setWindowTitle(f"Braking Eff - Act: {base_act}")
                self.act_group.win_hist.setWindowTitle(f"Histograms - Act: {base_act}")
                self.act_group.win_trail.setWindowTitle(f"Trail Braking - Act: {base_act}")

                plotters.draw_pedals(self.act_group.win_pedals.plot_widget, act_data)
                plotters.draw_steer(self.act_group.win_steer.plot_widget, act_data)
                plotters.draw_aero(self.act_group.win_aero.plot_widget, act_data)
                plotters.draw_pressures(self.act_group.win_press.plot_widget, act_data, p_min, p_max)
                plotters.draw_temperatures(self.act_group.win_temp.plot_widget, act_data)
                plotters.draw_dampers(self.act_group.win_damper.plot_widget, act_data)
                plotters.draw_slip(self.act_group.win_slip.plot_widget, act_data)
                plotters.draw_gg(self.act_group.win_gg.plot_widget, act_data)
                plotters.draw_balance(self.act_group.win_balance.plot_widget, act_data)
                plotters.draw_braking_eff(self.act_group.win_beff.plot_widget, act_data)
                plotters.draw_histograms(self.act_group.win_hist.layout_widget, act_data)
                plotters.draw_trail_braking(self.act_group.win_trail.layout_widget, act_data)
                self.act_group.show_all()
        
        # --- REF LOAD AND PLOT ---
        if self.ref_filepath:
            ref_data = load_telemetry_file(self.ref_filepath, rh_f, rh_r)
            if ref_data is not None:
                base_ref = os.path.basename(self.ref_filepath)
                self.ref_group.win_pedals.setWindowTitle(f"Pedals - Ref: {base_ref}")
                self.ref_group.win_steer.setWindowTitle(f"Steer - Ref: {base_ref}")
                self.ref_group.win_aero.setWindowTitle(f"Aero - Ref: {base_ref}")
                self.ref_group.win_press.setWindowTitle(f"Pressures - Ref: {base_ref}")
                self.ref_group.win_temp.setWindowTitle(f"Temperatures - Ref: {base_ref}")
                self.ref_group.win_damper.setWindowTitle(f"Dampers - Ref: {base_ref}")
                self.ref_group.win_slip.setWindowTitle(f"Slip - Ref: {base_ref}")
                self.ref_group.win_gg.setWindowTitle(f"GG - Ref: {base_ref}")
                self.ref_group.win_balance.setWindowTitle(f"Balance - Ref: {base_ref}")
                self.ref_group.win_beff.setWindowTitle(f"Braking Eff - Ref: {base_ref}")
                self.ref_group.win_hist.setWindowTitle(f"Histograms - Ref: {base_ref}")
                self.ref_group.win_trail.setWindowTitle(f"Trail Braking - Ref: {base_ref}")

                plotters.draw_pedals(self.ref_group.win_pedals.plot_widget, ref_data)
                plotters.draw_steer(self.ref_group.win_steer.plot_widget, ref_data)
                plotters.draw_aero(self.ref_group.win_aero.plot_widget, ref_data)
                plotters.draw_pressures(self.ref_group.win_press.plot_widget, ref_data, p_min, p_max)
                plotters.draw_temperatures(self.ref_group.win_temp.plot_widget, ref_data)
                plotters.draw_dampers(self.ref_group.win_damper.plot_widget, ref_data)
                plotters.draw_slip(self.ref_group.win_slip.plot_widget, ref_data)
                plotters.draw_gg(self.ref_group.win_gg.plot_widget, ref_data)
                plotters.draw_balance(self.ref_group.win_balance.plot_widget, ref_data)
                plotters.draw_braking_eff(self.ref_group.win_beff.plot_widget, ref_data)
                plotters.draw_histograms(self.ref_group.win_hist.layout_widget, ref_data)
                plotters.draw_trail_braking(self.ref_group.win_trail.layout_widget, ref_data)
                self.ref_group.show_all()

        # --- UPDATE METRICS AND TABLE ---
        if act_data is not None and ref_data is not None:
            deltas = metrics_engine.compare_laps(act_data, ref_data)
            
            self.lbl_delta_gci.setText(f"Grip: {deltas['gci_delta']:+.3f} G")
            self.lbl_delta_tc.setText(f"TC time: {deltas['tc_time_delta']:+.2f} s")
            self.lbl_delta_apex.setText(f"Apex Speed: {deltas['apex_speed_delta']:+.1f} km/h")
            self.lbl_delta_coast.setText(f"Coast time: {deltas['coast_time_delta']:+.2f} s")
            self.lbl_delta_brake.setText(f"Braking distance: {deltas['brake_dist_delta']:+.1f} m")
            
            def get_color(val):
                return "#2ecc71; font-weight: bold;" if val >= 0 else "#e74c3c; font-weight: bold;"
            
            self.lbl_delta_gci.setStyleSheet(f"color: {get_color(deltas['gci_delta'])}")
            self.lbl_delta_tc.setStyleSheet(f"color: {get_color(deltas['tc_time_delta'])}")
            self.lbl_delta_apex.setStyleSheet(f"color: {get_color(deltas['apex_speed_delta'])}")
            self.lbl_delta_coast.setStyleSheet(f"color: {get_color(deltas['coast_time_delta'])}")
            self.lbl_delta_brake.setStyleSheet(f"color: {get_color(deltas['brake_dist_delta'])}")

            act_corners = metrics_engine.get_top_corners(act_data, n, limit)
            ref_corners = metrics_engine.get_top_corners(ref_data, n, limit)
            
            self.corner_table.setRowCount(len(act_corners))
            for i, corner in enumerate(act_corners):
                self.corner_table.setItem(i, 0, QTableWidgetItem(f"{corner['time_pct']:.1f} %"))
                speed = corner['speed']
                ref_speed = ref_corners[i]['speed'] if i < len(ref_corners) else speed
                diff = speed - ref_speed
                item = QTableWidgetItem(f"{speed:.1f} km/h ({diff:+.1f})")
                color = "#2ecc71" if diff >= 0 else "#e74c3c"
                item.setForeground(QColor(color))
                self.corner_table.setItem(i, 1, item)
        
        # --- UPDATE THUMBNAILS ---
        self.update_thumbnail_sidebar()

    def update_thumbnail_sidebar(self):
        QApplication.processEvents()
        self.thumbnail_list_act.clear()
        self.thumbnail_list_ref.clear()
        
        for win in active_windows:
            if win.isVisible():
                title = win.windowTitle()
                target = win.layout_widget if hasattr(win, 'is_layout') and win.is_layout else win.plot_widget
                
                if target:
                    target.repaint()
                    QApplication.processEvents()
                    
                    pixmap = target.grab().scaled(140, 90, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    item = QListWidgetItem(QIcon(pixmap), title)
                    item.setData(Qt.ItemDataRole.UserRole, win)
                    
                    # Sort into the right box based on the title
                    if "Ref:" in title or "Ref " in title:
                        self.thumbnail_list_ref.addItem(item)
                    else:
                        self.thumbnail_list_act.addItem(item)

    def activate_window_from_thumbnail(self, item):
        win = item.data(Qt.ItemDataRole.UserRole)
        if win:
            win.show()
            win.raise_()
            win.activateWindow()

    def export_all_to_ai(self):
        export_dir = QFileDialog.getExistingDirectory(self, "Select folder for AI images")
        if export_dir:
            count = 0
            for win in active_windows:
                if win.isVisible():
                    safe_title = win.windowTitle().replace(" ", "_").replace("/", "").replace("&", "and").replace(":", "-")
                    filename = f"{safe_title}_{count}.png"
                    win.export_image_for_ai(os.path.join(export_dir, filename))
                    count += 1
            QMessageBox.information(self, "Done", f"Success! {count} images saved.")