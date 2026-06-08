#!/usr/bin/env python3
import os
import sys
import json
from ldparser import ldData  # varmista, että ldparser.py on samassa kansiossa

def summarize_ld_folder(folder):
    result = {}
    for fname in os.listdir(folder):
        if not fname.lower().endswith('.ld'):
            continue
        fpath = os.path.join(folder, fname)
        try:
            ld = ldData.fromfile(fpath)
        except Exception as e:
            print(f"Skipping {fname}: {e}")
            continue

        channels_summary = {}
        for chan in ld.channs:
            try:
                data = chan.data
                channels_summary[chan.name.upper()] = {
                    "min": float(data.min()),
                    "max": float(data.max()),
                    "mean": float(data.mean())
                }
            except Exception as e:
                print(f"Could not read channel {chan.name} in {fname}: {e}")

        result[fname] = {
            "driver": ld.head.driver,
            "vehicleid": ld.head.vehicleid,
            "venue": ld.head.venue,
            "event": ld.head.event.name if ld.head.event else "",
            "session": ld.head.event.session if ld.head.event else "",
            "short_comment": ld.head.short_comment,
            "datetime": ld.head.datetime.isoformat(),
            "channels": channels_summary
        }

    return result

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: summarize.py /path/to/ld/files")
        sys.exit(1)

    folder = sys.argv[1]
    summary = summarize_ld_folder(folder)
    print(json.dumps(summary, indent=2))
