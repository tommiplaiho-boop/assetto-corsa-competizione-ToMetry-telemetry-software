import os
import glob
from ld_to_csv import export_csv

def main():
    # 1. Määritetään LÄHDEKANSIO (ACC:n MoTeC-lokit)
    user_profile = os.environ.get('USERPROFILE')
    ld_dir = os.path.join(user_profile, 'Documents', 'Assetto Corsa Competizione', 'MoTeC')

    # 2. Määritetään KOHDEKANSIO (missä tämä skripti on)
    export_dir = os.getcwd()

    print(f"Luetaan .ld-tiedostot: {ld_dir}")
    print(f"Tallennetaan .csv-tiedostot: {export_dir}\n")

    if not os.path.exists(ld_dir):
        print("Lähdekansiota ei löytynyt!")
        return

    ld_files = glob.glob(os.path.join(ld_dir, '*.ld'))
    
    if not ld_files:
        print("Ei .ld-tiedostoja löytynyt.")
        return

    print(f"Löytyi {len(ld_files)} tiedostoa. Aloitetaan muunnos...\n")

    for ld_file in ld_files:
        # Otetaan pelkkä tiedostonimi ilman polkua ja vaihdetaan pääte
        fname_ld = os.path.basename(ld_file)
        fname_csv = fname_ld.replace('.ld', '.csv')
        
        # Rakennetaan polku kohdekansioon
        csv_path = os.path.join(export_dir, fname_csv)
        
        try:
            # Käytetään ld_to_csv.py:n logiikkaa tallentamiseen
            export_csv(ld_file, csv_path)
            print(f"✅ Muunnettu: {fname_ld} -> {fname_csv}")
        except Exception as e:
            print(f"❌ Virhe tiedostossa {fname_ld}: {e}")

    print("\nKaikki tiedostot käsitelty!")

if __name__ == "__main__":
    main()