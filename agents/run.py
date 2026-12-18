"""Rulează sistemul. Din rădăcina proiectului:

    python3 -m agents.run --reset --toate     # șterge baza generată și rulează zilele 1-4 (demonstrație)
    python3 -m agents.run --ziua 2            # o singură zi
"""
import argparse, os, shutil, sys
from .common import ROOT, DATA_DIR
from .manager import Manager
from .common import EroareAgent


def reset():
    for p in (os.path.join(DATA_DIR, "db"), os.path.join(DATA_DIR, "rapoarte"), os.path.join(DATA_DIR, "jurnal.jsonl"), os.path.join(DATA_DIR, ".lock"),
              os.path.join(ROOT, "site", "data"), os.path.join(ROOT, "admin", "data.js")):
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)


def main(argv=None):
    ap = argparse.ArgumentParser(description="JobLaȚintă: rulare multi-agent")
    ap.add_argument("--ziua", type=int, help="numărul zilei de rulat (1-4 în demonstrație)")
    ap.add_argument("--toate", action="store_true", help="rulează zilele 1-4 în ordine")
    ap.add_argument("--reset", action="store_true", help="șterge înainte baza și rapoartele generate")
    ap.add_argument("--forteaza", action="store_true", help="ignoră lock-ul (doar dacă o rulare anterioară a rămas blocată)")
    a = ap.parse_args(argv)
    if a.reset:
        reset()
    zile = [1, 2, 3, 4] if a.toate else [a.ziua] if a.ziua else []
    if not zile:
        ap.error("alege --ziua N sau --toate")
    m = Manager()
    for z in zile:
        try:
            r = m.ruleaza(z, forteaza=a.forteaza)
        except EroareAgent as e:
            print(f"EROARE {e.cod}: {e.mesaj}")
            return 1
        c = r["rezultate"]
        print(f"Ziua {z} ({r['data']}): {r['status']} | noi {c['noi']} (publicate {c['noi_publicate']}, în așteptare {c['noi_in_asteptare']}, respinse {c['noi_respinse']}) | "
              f"modificate {c['modificate']} | duplicate {c['duplicate_legate']} | monitor {r['monitor']} | publice {r['totaluri']['publice']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
