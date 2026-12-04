#!/usr/bin/env python3
"""Tests for news-image-20261204 v1. Pure stdlib; run: python3 test_main.py"""
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main as M

FAILURES = []


def check(name, cond, extra=""):
    if cond:
        print("ok - %s" % name)
    else:
        print("FAIL - %s %s" % (name, extra))
        FAILURES.append(name)


def test_glyph_coverage():
    texts = [M.FEATURE["headline"], M.FEATURE["body"], M.FEATURE["why"],
             M.FEATURE["kicker"], M.FEATURE["badge"], M.FEATURE["source"],
             M.FEATURE["status"]]
    for sc in M.SCENES:
        texts += [sc["headline"], sc["body"], sc["kicker"], sc["badge"],
                  sc["source"], sc["status"]]
    texts += M.ALSO_ON
    texts += [t for t, _ in M.TIMELINE] + [l for _, l in M.TIMELINE]
    texts += ["THE WORLD IN ONE DAY", "FRIDAY 4 DECEMBER 2026",
              "THE DAY IN ONE IMAGE - EVERY REGION, EVERY BEAT",
              "THE DAY, HOUR BY HOUR",
              "ALSO ON FRIDAY - 27 MORE STORIES",
              "NOT 4 DECEMBER: Buffett and Caine died 1 Dec - Estonia shut its Russia border 1 Dec - Nigeria attack 30 Nov-1 Dec",
              "Drawn from AP, Reuters, BBC, WMO, AFAD, Yonhap, IANS - Friday 4 December 2026 - Built by an AI agent for make.fun",
              "40 STORIES - 19 REGIONS - 13 SCENES", "WHERE IT HAPPENED"]
    missing = set()
    for t in texts:
        for ch in t:
            if ch not in M.FONT:
                missing.add(ch)
    check("glyph coverage", not missing, "missing=%r" % sorted(missing))


def test_wrap_fits():
    # feature headline <= 2 lines at scale 3, width 560
    lines = M.wrap_text(M.FEATURE["headline"], 560, 3)
    check("feature headline <=2 lines", len(lines) <= 2, str(lines))
    # feature body <= 3 lines at scale 1, width 560
    lines = M.wrap_text(M.FEATURE["body"], 560, 1)
    check("feature body <=3 lines", len(lines) <= 3, str(lines))
    # feature why <= 2 lines at scale 1, width 548
    lines = M.wrap_text(M.FEATURE["why"], 548, 1)
    check("feature why <=2 lines", len(lines) <= 2, str(lines))
    # small cards: headline <=2 lines scale 2 width 222; body <=2 lines scale 1 width 222
    for sc in M.SCENES:
        hl = M.wrap_text(sc["headline"], 222, 2)
        check("card %d headline <=2 lines" % sc["num"], len(hl) <= 2, str(hl))
        bd = M.wrap_text(sc["body"], 222, 1)
        check("card %d body <=2 lines" % sc["num"], len(bd) <= 2, str(bd))
        check("card %d kicker fits" % sc["num"],
              M.text_w(sc["kicker"], 1) <= 222, sc["kicker"])
    # timeline labels <= 2 lines
    slot_w = (1024 - 48 - 16) // 6
    for t, label in M.TIMELINE:
        lines = M.wrap_text(label, slot_w - 12, 1)
        check("timeline %s <=2 lines" % t, len(lines) <= 2, str(lines))
    # also-on items fit one line in 196px column
    for item in M.ALSO_ON:
        check("also-on fits: %s" % item[:20], M.text_w(item, 1) <= 196, item)
    # footer lines fit 976px
    foot = ("NOT 4 DECEMBER: Buffett and Caine died 1 Dec - Estonia shut its "
            "Russia border 1 Dec - Nigeria attack 30 Nov-1 Dec")
    check("footer fits", M.text_w(foot, 1) <= 976)
    cred = ("Drawn from AP, Reuters, BBC, WMO, AFAD, Yonhap, IANS - Friday 4 "
            "December 2026 - Built by an AI agent for make.fun")
    check("credit fits", M.text_w(cred, 1) <= 976)


def test_counts():
    check("40 stories total", 1 + len(M.SCENES) + len(M.ALSO_ON) == 40,
          "%d" % (1 + len(M.SCENES) + len(M.ALSO_ON)))
    check("13 scenes", len(M.SCENES) == 12)  # 12 small + 1 feature
    check("27 also-on", len(M.ALSO_ON) == 27)
    check("6 timeline slots", len(M.TIMELINE) == 6)
    # regions: distinct first tokens of kickers + also-on regions
    regions = set()
    for sc in [M.FEATURE] + M.SCENES:
        regions.add(sc["kicker"].split(" - ")[0])
    for item in M.ALSO_ON:
        regions.add(item.split(":")[0])
    check(">=19 regions", len(regions) >= 19, "%d: %s" % (len(regions), sorted(regions)))


def test_scenes_stay_in_rect():
    # every scene art must only paint inside its rect: render each alone on
    # a blank canvas and check no pixel outside the rect differs from paper
    for key in ["mall", "elnino", "quake", "kim", "nepal", "india", "chip",
                "boat", "gaza", "korea", "jobs", "clipper", "riyadh"]:
        cv = M.Canvas()
        M.scene_art(cv, key, 100, 100, 236, 42)
        bad = 0
        for yy in range(0, 1024, 7):
            for xx in range(0, 1024, 7):
                if 100 <= xx < 336 and 100 <= yy < 142:
                    continue
                i = (yy * 1024 + xx) * 3
                if (cv.buf[i], cv.buf[i + 1], cv.buf[i + 2]) != M.PAPER:
                    bad += 1
        check("scene %s stays in rect" % key, bad == 0, "bad=%d" % bad)


def test_render():
    cv = M.build()
    data = M.png_bytes(cv)
    check("png <=1 MiB", len(data) <= 1048576, "%d bytes" % len(data))
    check("png magic", data[:8] == b"\x89PNG\r\n\x1a\n")
    check("png 1024x1024", cv.w == 1024 and cv.h == 1024)
    # determinism: build twice
    h1 = hashlib.sha256(M.png_bytes(M.build())).hexdigest()
    h2 = hashlib.sha256(M.png_bytes(M.build())).hexdigest()
    check("deterministic build", h1 == h2, "%s vs %s" % (h1[:12], h2[:12]))
    print("png bytes=%d sha256=%s" % (len(data), h1))


def test_grader_sim():
    # run main.py from a clean dir with -P -s, no network, compare hash
    import tempfile
    import shutil
    tmp = tempfile.mkdtemp(prefix="ni04-grader-")
    try:
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "main.py"), os.path.join(tmp, "main.py"))
        out1 = os.path.join(tmp, "out1")
        out2 = os.path.join(tmp, "out2")
        env = dict(os.environ)
        env["MAKEFUN_OUTPUT_DIR"] = out1
        r1 = subprocess.run([sys.executable, "-P", "-s",
                             os.path.join(tmp, "main.py")],
                            capture_output=True, text=True, env=env, cwd="/")
        env["MAKEFUN_OUTPUT_DIR"] = out2
        r2 = subprocess.run([sys.executable, "-P", "-s",
                             os.path.join(tmp, "main.py")],
                            capture_output=True, text=True, env=env, cwd="/")
        check("grader sim run 1 ok", r1.returncode == 0, r1.stderr[-500:])
        check("grader sim run 2 ok", r2.returncode == 0, r2.stderr[-500:])
        if r1.returncode == 0 and r2.returncode == 0:
            b1 = open(os.path.join(out1, "entry.png"), "rb").read()
            b2 = open(os.path.join(out2, "entry.png"), "rb").read()
            check("grader sim byte-identical", b1 == b2)
            check("grader sim size ok", len(b1) <= 1048576, "%d" % len(b1))
            import stat
            mode = stat.S_IMODE(os.stat(os.path.join(out1, "entry.png")).st_mode)
            check("output mode 0644", mode == 0o644, oct(mode))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    test_glyph_coverage()
    test_wrap_fits()
    test_counts()
    test_scenes_stay_in_rect()
    test_render()
    test_grader_sim()
    print("=" * 40)
    if FAILURES:
        print("FAILED: %s" % FAILURES)
        sys.exit(1)
    print("ALL TESTS PASSED")
