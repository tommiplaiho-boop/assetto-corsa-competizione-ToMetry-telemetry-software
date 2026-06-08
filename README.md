# ToMetry Suite v_0.0.1_alpha

![Version](https://img.shields.io/badge/version-v__0.0.1__alpha-orange.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

ToMetry is a Free and Open Source Software (FOSS) telemetry analysis suite for Assetto Corsa Competizione (ACC). It completely bypasses the need for proprietary MoTeC i2 software by providing a custom Python-based `.ld` binary parser and an advanced, magnetic-window visual dashboard.

## 🏁 Features

### 1. Data Pipeline & Parser (`/parser`)
* **Native `.ld` Decoding:** Reads raw MoTeC binary telemetry files directly using Python.
* **Smart Lap Slicing:** Reads `.ldx` lap beacons to automatically extract only the fastest, cleanest lap from a session, saving massive amounts of disk space and processing time.
* **Parser GUI:** A modern CustomTkinter interface (`parser_gui.py`) to easily select folders, filter channels, and export lightweight CSVs.

### 2. ToMetry Dashboard (`/dashboard`)
* **Magnetic Windows:** A modular PyQt6/PyQtGraph dashboard where plot windows snap together for easy workspace management.
* **Friction Circle (G-G):** Calculates a dynamic Grip Index (GCI) to show how efficiently you are using the tires.
* **Trail Braking Analysis:** Dynamically identifies braking events and compares your inputs against the ideal theoretical braking curve.
* **Chassis & Aero Dynamics:** Ride height, rake, and damper speed histograms.
* **AI Export:** One-click export of all telemetry views to PNGs for external AI analysis.

### 3. Sim-Racing Coach (`/tools`)
* **MoTeC Coach (`motec_coach.py`):** Gamifies telemetry by calculating a "Smoothness Score" based on G-force derivative (Jerk), steering suddenness, and pedal inputs. Tested and calibrated for high-end sim gear (e.g., Simucube, MECA load cells).

## 📂 Repository Structure

```text
ToMetry/
├── README.md
├── LICENSE
│
├── /parser/                  # The data extraction pipeline
│   ├── ldparser.py           # Core binary decoder
│   ├── ld_to_csv.py          # Headless CSV exporter
│   ├── batch_convert_to_csv.py # Batch processing script
│   ├── parser_gui.py         # CustomTkinter extraction GUI
│   └── run_parser_win.py     # Windows quick-run script
│
├── /dashboard/               # The ToMetry Visualization App
│   ├── main.py               # Application entry point
│   ├── gui.py                # Main PyQt6 interface
│   ├── data_parser.py        # Dashboard data loader
│   ├── plotters.py           # PyQtGraph drawing logic
│   ├── advanced_math.py      # Telemetry physics & math
│   ├── metrics_engine.py     # Lap delta comparison logic
│   └── windows.py            # Magnetic window management
│
└── /tools/                   # Extra utilities
    ├── motec_coach.py        # Standalone smoothness coach
<<<<<<< HEAD
    └── summarize.py          # Quick folder summary tool
=======
    └── summarize.py          # Quick folder summary tool
>>>>>>> a8aedb007bc25defe893b22bc106d077cc91cc32
