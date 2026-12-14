"""
integrate.py  --  OWNER: Person 4
=================================
Applies the shared UI layer (ui.py) to every page, automatically and safely.

Run it from the project folder (venv active) AFTER you have placed the
teammates' latest files into pages/:

    python integrate.py

What it does to each page file (UI only, never the page's logic):
  1. makes a backup copy in  backup_before_ui/<timestamp>/
  2. after the st.set_page_config(...) line, inserts:  import of ui + apply_theme()
  3. replaces the page's first st.title(...) line with a styled page_header(...)
  4. appends prev/next navigation (nav_footer) at the end
It is idempotent: running it twice does not add anything twice.
To undo: copy the files back from the backup folder.
"""

import datetime
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MARK = "# --- UI LAYER (added by integrate.py) ---"

HEADERS = {
    "Home.py": dict(key="home", kicker="Track 04 · Post-quantum cryptography",
                    title="Shor vs Lattices",
                    subtitle="Why quantum computers break RSA, and why lattice cryptography survives.",
                    badges=("Interactive tutorial", "5-minute tour")),
    "pages/1_Shor.py": dict(key="shor", kicker="Step 1 of 4 · The attack",
                            title="Shor's algorithm: how a quantum computer finds the period",
                            subtitle="Factoring hides a repeating pattern. The QFT makes it show up as spikes.",
                            badges=("Brief requirement 3", "QFT", "Period finding")),
    "pages/2_Lattices.py": dict(key="lattices", kicker="Step 2 of 4 · The new ground",
                                title="Lattices and the Shortest Vector Problem",
                                subtitle="Easy in 2 dimensions, hopeless in hundreds.",
                                badges=("Brief requirement 1", "SVP", "Good vs bad basis")),
    "pages/3_LWE_Noise.py": dict(key="lwe", kicker="Step 3 of 4 · The defence",
                                 title="Learning With Errors: how a little noise makes a lock",
                                 subtitle="Tiny random errors turn easy algebra into a hard lattice problem.",
                                 badges=("Brief requirement 2", "LWE", "Kyber / ML-KEM")),
    "pages/4_Showdown.py": dict(key="showdown", kicker="Step 4 of 4 · The verdict",
                                title="Showdown: why Shor breaks RSA but not lattices",
                                subtitle="Structure is RSA's weakness. Noise is LWE's strength.",
                                badges=("Brief requirement 3", "Comparison")),
}


def patch(rel, cfg, backup_dir):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print(f"  !! {rel} not found, skipped")
        return False
    src = open(path, encoding="utf-8").read()
    if MARK in src:
        print(f"  = {rel}: already integrated, skipped")
        return True
    os.makedirs(os.path.join(backup_dir, os.path.dirname(rel)), exist_ok=True)
    shutil.copy2(path, os.path.join(backup_dir, rel))

    lines = src.split("\n")
    # 1) find the set_page_config statement (may span several lines)
    start = next((i for i, l in enumerate(lines) if l.strip().startswith("st.set_page_config(")), None)
    if start is None:
        print(f"  !! {rel}: no st.set_page_config(...) line found, skipped (file unchanged)")
        return False
    end, depth = start, 0
    for j in range(start, len(lines)):
        depth += lines[j].count("(") - lines[j].count(")")
        if depth <= 0:
            end = j
            break
    import_block = [
        "",
        MARK,
        "import os as _os, sys as _sys  # noqa: E401",
        "_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)) if __file__.endswith('Home.py') "
        "else _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))",
        "from ui import apply_theme, page_header, nav_footer  # noqa: E402",
        "apply_theme()",
    ]
    lines = lines[:end + 1] + import_block + lines[end + 1:]

    # 2) replace first single-line st.title(...) with page_header(...)
    header = (f"page_header({cfg['key']!r}, {cfg['kicker']!r}, {cfg['title']!r}, "
              f"{cfg['subtitle']!r}, badges={tuple(cfg['badges'])!r})")
    t = next((i for i, l in enumerate(lines) if re.match(r"^st\.title\(.*\)\s*$", l)), None)
    if t is not None:
        lines[t] = header + "  # replaced st.title (UI layer)"
        # Home also has a subheader repeating the subtitle: drop it
        if rel == "Home.py" and t + 1 < len(lines) and lines[t + 1].startswith("st.subheader("):
            lines[t + 1] = "# (subheader moved into page_header)"
    else:
        ins = lines.index("apply_theme()") + 1
        lines.insert(ins, header)

    # 3) navigation footer
    lines += ["", MARK, f"nav_footer({cfg['key']!r})", ""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    print(f"  + {rel}: UI layer applied")
    return True


def main():
    if not os.path.exists(os.path.join(ROOT, "ui.py")):
        sys.exit("ui.py is missing from the project folder.")
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = os.path.join(ROOT, "backup_before_ui", stamp)
    print(f"Backups go to: {backup_dir}")
    ok = all(patch(rel, cfg, backup_dir) for rel, cfg in HEADERS.items())
    print("Done." if ok else "Done, with warnings above.")
    print("Next: python tests/smoke_test.py   then   streamlit run Home.py")


if __name__ == "__main__":
    main()
