import os
import glob
import json
import numpy as np
from ldparser import ldData

def main():
    # Etsitään automaattisesti Windowsin profiilikansio ja sieltä ACC:n MoTeC-kansio
    user_profile = os.environ.get('USERPROFILE')
    ld_dir = os.path.join(user_profile, 'Documents', 'Assetto Corsa Competizione', 'MoTeC')

    print(f"Etsitään .ld-tiedostoja kansiosta:\n{ld_dir}\n")

    if not os.path.exists(ld_dir):
        print("Kansiota ei löytynyt! Varmista, että olet ajanut ACC:tä ja tallentanut telemetriaa (MoTeC Workspace aktivoituna pelin asetuksista).")
        return

    # Kerätään juuri ne kanavat, jotka sinua kiinnostavat sim-racingissa
    channels_of_interest = ["SPEED", "THROTTLE", "BRAKE", "GEAR", "RPMS"]
    all_data = {}

    ld_files = glob.glob(os.path.join(ld_dir, '*.ld'))
    if not ld_files:
        print("Ei .ld-tiedostoja löydetty. Käy ajamassa muutama kierros ACC:ssä!")
        return

    print("Käsitellään tiedostoja...")

    for f in ld_files:
        fname = os.path.basename(f)
        try:
            l = ldData.fromfile(f)
            file_data = {
                "driver": l.head.driver,
                "vehicleid": l.head.vehicleid,
                "venue": l.head.venue,
                "event": l.head.event.name if l.head.event else "",
                "session": l.head.event.session if l.head.event else "",
                "short_comment": l.head.short_comment,
                "datetime": l.head.datetime.isoformat(),
                "channels": {}
            }

            for chan in l.channs:
                if chan.name in channels_of_interest:
                    try:
                        data = chan.data
                        if len(data) > 0:
                            file_data["channels"][chan.name] = {
                                "min": float(np.min(data)),
                                "max": float(np.max(data)),
                                "mean": float(np.mean(data))
                            }
                        else:
                            file_data["channels"][chan.name] = {"min": None, "max": None, "mean": None}
                    except Exception as e:
                        file_data["channels"][chan.name] = {"min": None, "max": None, "mean": None}

            all_data[fname] = file_data

        except Exception as e:
            print(f"Tiedoston {fname} lukeminen epäonnistui: {e}")

    # Tulostetaan kauniisti muotoiltuna JSONina konsoliin
    print("\n" + json.dumps(all_data, indent=2))
    print(f"\n✅ Valmis! Käsitelty {len(ld_files)} tiedostoa.")

if __name__ == "__main__":
    main()