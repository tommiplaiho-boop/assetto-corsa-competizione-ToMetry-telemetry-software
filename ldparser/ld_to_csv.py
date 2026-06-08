#!/usr/bin/env python3
import sys
import pandas as pd
import numpy as np
from ldparser import ldData

# Määritetään vain kriittiset kanavat tiedostokoon pienentämiseksi
CORE_CHANNELS = [
    "SPEED", "THROTTLE", "BRAKE", "STEERANGLE", 
    "G_LAT", "G_LON", "GEAR", "RPMS", "LAP_BEACON"
]

def export_csv(ld_file, out_csv):
    ld = ldData.fromfile(ld_file)
    series_list = []

    for ch in ld.channs:
        # Otetaan mukaan vain CORE_CHANNELS-listalla olevat kanavat
        if ch.name.upper() in CORE_CHANNELS:
            try:
                time_index = np.arange(len(ch.data)) / ch.freq
                s = pd.Series(ch.data, index=time_index, name=ch.name.upper())
                series_list.append(s)
            except Exception as e:
                print(f"Skip {ch.name}: {e}")

    if not series_list:
        print("Ei kriittistä dataa löytynyt!")
        return

    # Yhdistetään ja synkronoidaan
    df = pd.concat(series_list, axis=1)
    df = df.sort_index().ffill().fillna(0)

    # Poistetaan mahdollinen vanha TIME ja asetetaan uusi tarkka aikaleima
    if 'TIME' in df.columns:
        df = df.drop(columns=['TIME'])
    df.index.name = 'TIME'
    df = df.reset_index()

    # Tallennetaan pakattuna tai tavallisena CSV:nä
    # Jos tiedosto on silti iso, voit kokeilla tallentaa .zip tai .gz päätteellä
    df.to_csv(out_csv, index=False)
    print(f"Valmis! Lite-tiedosto kirjoitettu: {out_csv}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: ld_to_csv.py input.ld output.csv")
        sys.exit(1)
    export_csv(sys.argv[1], sys.argv[2])