Gap-Aware Handover - Simulation software
CPIT-475 Wireless Networks, King Abdulaziz University
Abdullah Aljadani (2342239)

This is the software that goes with the report
"Gap-Aware Handover: Bridging Known Coverage Gaps Between Cellular Towers".
It simulates a phone crossing a coverage gap between two base stations and
compares today's 3GPP procedure with the proposed Gap-Aware Handover.

------------------------------------------------------------
1. Run it online (nothing to install)
------------------------------------------------------------
Open https://abdullah-aljadani.github.io/gap-aware-ui/
The page runs gap_sim.py in the browser.

------------------------------------------------------------
2. Run it on your own computer
------------------------------------------------------------
Needs Python 3 and NumPy.

  1. Open this folder in a terminal (or in VS Code).
  2. pip install numpy
  3. python gap_aware_ui.py

The simulator opens in your browser. Every number in it is computed by
gap_sim.py on your computer, and the terminal prints each run.
Press Ctrl+C in the terminal to stop.

------------------------------------------------------------
3. Reproduce the results of the report
------------------------------------------------------------
  python gap_sim.py

This runs the Monte Carlo simulation (20,000 crossings per point, seed 2026)
and writes results.json. It gives every number in Section 4 of the report,
for example for a 1 km gap at 120 km/h:

  Scheme                     Delay after exit   Sessions lost   Video stalls
  A. Baseline                0.80 s             100%            100%
  C. Retention only          0.45 s             0%              100%
  D. Gap-Aware Handover      0.12 s             0%              3%

------------------------------------------------------------
Files
------------------------------------------------------------
  gap_sim.py        the simulation model (Appendix C of the report)
  gap_aware_ui.py   computes the seven equations, connects the page to
                    gap_sim.py and starts the local server
  index.html        the user interface (animation, results, equations)
  README.txt        this file

------------------------------------------------------------
What the simulator shows
------------------------------------------------------------
  - Two cars crossing the same gap: one with today's procedure,
    one with Gap-Aware Handover, on a timeline that can be scrubbed.
  - Sliders for gap length, speed, T311 and gap-map accuracy.
  - "What if" options: the map predicts the wrong exit cell (the car
    leaves the gap at tower C), or the car stops 60 s inside the gap.
  - The seven equations of the report (0 to 6) with your settings,
    including Equation 6: when the scheme starts.
