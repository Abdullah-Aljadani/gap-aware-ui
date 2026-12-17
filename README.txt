Gap-Aware Handover - Simulation software
CPIT-475 Wireless Networks, King Abdulaziz University
Abdullah Aljadani (2342239)

This is the software that goes with the report
"Gap-Aware Handover: Bridging Known Coverage Gaps Between Cellular Towers".
It simulates a phone crossing a coverage gap between two base stations and
compares today's 3GPP procedure with the proposed Gap-Aware Handover.

============================================================
1. Open the user interface (UI)
============================================================
The user interface is the file index.html. Open it in one of three ways:

  a) Online: https://abdullah-aljadani.github.io/gap-aware-ui/
     (or scan the QR code in Appendix D of the report).

  b) Double-click index.html in this folder.
     It opens in your web browser. Nothing to install.
     - With internet: the page loads Python in the browser and runs
       gap_sim.py, so every number matches the report exactly.
     - Without internet: the page runs a JavaScript copy of the same
       model; numbers can differ from the report by about one
       percentage point.
     The box at the top of the page says which one is running.

  c) On your computer with Python (needs Python 3 and NumPy):
       pip install numpy
       python gap_aware_ui.py
     The same index.html opens in your browser, every number is computed
     by gap_sim.py on your computer, and the terminal prints each run.
     Press Ctrl+C in the terminal to stop.

------------------------------------------------------------
What to try in the UI
------------------------------------------------------------
  - Press Play: two cars cross the same gap, one with today's procedure
    and one with Gap-Aware Handover. Drag the timeline to move in time.
  - Choose "Typical 1 km": today's procedure loses the session and the
    video stalls; Gap-Aware Handover hands over in about 0.12 s.
  - Change the sliders: gap length, speed, T311 and gap-map accuracy.
  - "What if": the map predicts the wrong exit cell (the car leaves the
    gap at tower C), or the car stops 60 s inside the gap. The session
    is still kept.
  - Scroll down to the seven equations of the report (0 to 6) with your
    settings, including Equation 6: when the scheme starts.

============================================================
2. Reproduce the results of the report
============================================================
  python gap_sim.py

This runs the Monte Carlo simulation (20,000 crossings per point, seed 2026)
and writes results.json (already included). It gives every number in
Section 4 of the report, for example for a 1 km gap at 120 km/h:

  Scheme                     Delay after exit   Sessions lost   Video stalls
  A. Baseline                0.80 s             100%            100%
  C. Retention only          0.45 s             0%              100%
  D. Gap-Aware Handover      0.12 s             0%              3%

============================================================
Files
============================================================
  index.html        the user interface: animation, results, equations
  gap_sim.py        the simulation model (Appendix C of the report)
  gap_aware_ui.py   computes the seven equations, connects the UI to
                    gap_sim.py and starts the local server (option c)
  results.json      the results of gap_sim.py (Section 4 of the report)
  README.txt        this file
