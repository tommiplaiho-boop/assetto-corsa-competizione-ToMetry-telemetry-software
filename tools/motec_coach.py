import pandas as pd
import numpy as np
import os
import glob
import json
from datetime import datetime

HISTORY_FILE = "smoothness_history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

def analyze_smoothness(df):
    """
    Laskee todellisen Smoothness Scoren G-voimien, ohjauksen ja polkimien perusteella.
    Ottaen huomioon aikasynkronoinnin (dt).
    """
    if df.empty or 'SPEED' not in df.columns:
        return None
        
    # Suodatetaan pois varikolla seisominen
    racing_df = df[df['SPEED'] > 30].copy()
    if racing_df.empty:
        return None

    # Lasketaan aika-askel (dt) riveittäin. Jos puuttuu, oletus 0.02s
    if 'TIME' in racing_df.columns:
        dt = racing_df['TIME'].diff().median()
        if dt <= 0 or pd.isna(dt): dt = 0.02
    else:
        dt = 0.02

    # 1. Alustan levottomuus (Jerk = G-voimien muutosnopeus)
    dG_lat = racing_df['G_LAT'].diff() / dt
    dG_lon = racing_df['G_LON'].diff() / dt
    jerk = np.sqrt(dG_lat**2 + dG_lon**2)

    # 2. Ohjauksen äkkinäisyys (Simucube)
    if 'STEERANGLE' in racing_df.columns:
        dSteer = racing_df['STEERANGLE'].diff().abs() / dt
    else:
        dSteer = pd.Series([0]*len(racing_df))

    # 3. Polkimien äkkinäisyys (MECA)
    dThrottle = racing_df['THROTTLE'].diff().abs() / dt
    dBrake = racing_df['BRAKE'].diff().abs() / dt

    # Lasketaan yhdistetty Score (Painotettu: 45% Jerk, 5% Steer, 1% polkimet)
    score = (jerk.mean() * 0.45) + (dSteer.mean() * 0.05) + (dThrottle.mean() * 0.01) + (dBrake.mean() * 0.01)
    
    return score

def main():
    csv_files = glob.glob("*.csv")
    if not csv_files:
        print("❌ Ei CSV-tiedostoja löytynyt. Aja ensin batch_convert_to_csv.py")
        return

    csv_files.sort()
    history_data = load_history()
    
    existing_files = [item['file'] for item in history_data]
    new_data_found = False

    for f in csv_files:
        if f not in existing_files:
            try:
                df = pd.read_csv(f)
                score = analyze_smoothness(df)
                if score is not None:
                    # Poimitaan pvm tiedostonimestä
                    parts = f.split('-')
                    if len(parts) >= 3:
                        # Oletetaan muoto: ...-YYYY.MM.DD-HH.MM.SS.csv
                        date_str = f"{parts[-2]} {parts[-1].replace('.csv', '').replace('.', ':')}"
                    else:
                        date_str = f

                    history_data.append({
                        'file': f,
                        'date': date_str,
                        'score': round(score, 3)
                    })
                    new_data_found = True
            except Exception as e:
                print(f"⚠️ Virhe tiedoston {f} analysoinnissa: {e}")
                continue

    # JÄRJESTETÄÄN HISTORIA PÄIVÄMÄÄRÄN MUKAAN (AINA)
    if history_data:
        history_data.sort(key=lambda x: x['date'])

    if new_data_found:
        save_history(history_data)

    if not history_data:
        print("❌ Ei analysoitavaa dataa.")
        return

    current = history_data[-1]
    
    print("\n" + "="*60)
    print(f"🏎️  MOTEC COACH v3.0 - HALL OF FAME")
    print(f"Uusin sessio: {current['date']}")
    print(f"Smoothness Score: {current['score']:.3f}")
    print("="*60)

    if len(history_data) > 1:
        last_5 = history_data[-5:]
        scores = [item['score'] for item in last_5]
        avg_score = np.mean(scores)
        trend = ((avg_score - current['score']) / avg_score) * 100
        
        print(f"\nTRENDI (Viimeiset 5 sessiota):")
        if trend > 0:
            print(f"📈 KEHITYSTÄ! Olet {trend:.1f}% tasaisempi kuin viime aikoina keskimäärin.")
        else:
            print(f"📉 Jalka on tänään hieman levoton (ero: {abs(trend):.1f}% keskiarvoon).")

        print("\nHISTORIA (Kronologinen järjestys):")
        for item in last_5:
            marker = "⭐" if item['score'] == min([x['score'] for x in history_data]) else "  "
            print(f"{marker} {item['date']} | Score: {item['score']:.3f}")

        best_ever = min(history_data, key=lambda x: x['score'])
        print(f"\nKAUSIEN PARAS (All-Time Record): {best_ever['score']:.3f} ({best_ever['date']})")
    else:
        print("\nEnsimmäinen merkintä tallennettu.")

    print("="*60 + "\n")

if __name__ == "__main__":
    main()