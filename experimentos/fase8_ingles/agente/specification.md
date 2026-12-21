# Calibration of measuring instruments (made-up data)

A plant has 8 measuring instruments in 3 cells (Turning, Grinding, Final inspection). Before using an instrument to release parts, the metrologist checks whether it is fit. The tool shows a board with all the instruments and says which ones can be used today.

## Data of each instrument

- Key (for example «CAL-01»), kind (caliper, micrometer or indicator) and cell.
- **Tolerance** of the instrument: the largest error allowed. Calipers and indicators have it in millimetres (mm); micrometers, in microns (µm; 1 mm = 1000 µm).
- **Measured error** in the last calibration: what the laboratory measured against the standard, in the same unit as its tolerance. It is valid for **90 days** from the day it was calibrated.
- **Uncertainty** of the laboratory's certificate: the laboratory reports it on the certificate. Sometimes the certificate has not arrived yet and the uncertainty **is not known** (it is not zero).

## Rule

An instrument is **FIT** if:
- its calibration is current (no more than 90 days have gone by), and
- the uncertainty is known, and
- the measured error (in absolute value) plus the uncertainty does not exceed the tolerance.

Otherwise its state is, in this order:
1. **EXPIRED**: the calibration is more than 90 days old. Its old error is not used for anything.
2. **NO CERTIFICATE**: the uncertainty is missing. Nothing can be decided.
3. **WITHDRAW**: the error plus the uncertainty exceeds the tolerance.

## Events

- **Select** an instrument: shows its detail.
- **Calibrate** the selected instrument: the laboratory measures it today. The new measured error comes from a laboratory table (made up) by instrument; the calibration date is today. Calibrating does not change the uncertainty of the certificate.
- **Certificate arrived** for the selected instrument: the laboratory reports its uncertainty (from a made-up table).
- **Next day** and **Next week**: the clock of days moves forward 1 or 7.
- **Undo** the last change and **Restart** to the initial data.

## Initial data (today is day 1)

Make up 8 instruments so that at the start there are at least: 4 fit, 1 expired, 1 with no certificate and 1 to withdraw, and at least one expires within the next 14 days. At least 2 are micrometers (in µm).

## Screen

- One card per instrument with its key, cell, state with a color (fit green, expired gray, no certificate purple, withdraw red) and the days of validity it has left.
- One indicator per cell: how many fit instruments it has.
- The detail of the selected one: its calculation («error 0.012 mm + uncertainty 0.005 mm = 0.017 mm, tolerance 0.020 mm»), where each number comes from (measured, reported) and whether something is expired or missing.

## Properties

Write at least 20, including: the state worked out by hand for each initial instrument; that no event makes up or erases an uncertainty except Certificate arrived, Undo and Restart; that only Calibrate renews an error; that the clock only goes back with Undo or Restart; that the screen says what is calculated; and that everything that can be done is on the screen.
