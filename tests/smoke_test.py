"""
tests/smoke_test.py  --  OWNER: Person 4
========================================
Opens every page headlessly, presses the main buttons, and reports any
Python exception. Run it after every merge, before deploying:

    python tests/smoke_test.py

"ALL PAGES OK" means no page crashed. (It does not judge how things look -
still click through the app yourself.)
"""

import os
import sys

from streamlit.testing.v1 import AppTest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

PAGES = ["Home.py", "pages/1_Shor.py", "pages/2_Lattices.py",
         "pages/3_LWE_Noise.py", "pages/4_Showdown.py"]


def press_all_buttons(at, rounds=1):
    """Click every button once (twice for measurement-style pages)."""
    for _ in range(rounds):
        for i in range(len(at.button)):
            if i < len(at.button):
                at.button[i].click().run()
                if at.exception:
                    return at
    return at


failed = []
for rel in PAGES:
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print(f"MISSING  {rel}")
        failed.append(rel)
        continue
    try:
        at = AppTest.from_file(path, default_timeout=90).run()
        if not at.exception:
            at = press_all_buttons(at, rounds=3)
        if at.exception:
            print(f"ERROR    {rel}")
            for e in at.exception:
                print("         ", e.message)
                for line in (e.stack_trace or [])[-3:]:
                    print("          ", line.strip().splitlines()[0])
            failed.append(rel)
        else:
            print(f"OK       {rel}")
    except Exception as ex:  # page could not even start
        print(f"CRASH    {rel}: {ex}")
        failed.append(rel)

print()
print("ALL PAGES OK" if not failed else f"PROBLEMS IN: {', '.join(failed)}")
sys.exit(1 if failed else 0)
