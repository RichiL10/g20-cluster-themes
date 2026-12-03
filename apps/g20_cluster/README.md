# G20 Cluster

The M view look on a BMW G20 3 Series with the 12.3" Live Cockpit Professional (iDrive 7, MGU), with the phone's map
between the two scales. Installed through the community MGU Store from this repository.

It is bimmer-lab's [Cluster Themes](https://github.com/bimmer-lab/apps) (MIT) with its own app id, `g20_cluster`, so it
installs next to the original without a conflict. Every Cluster Themes theme is still here; the G20 ones are the defaults.

## What it shows

| Where | What |
|---|---|
| Left scale | speed, M view track shape with the straight top part, red needle |
| Right scale | revs 0-8, yellow and red marks from the redline, the gear (turns red at the shift point) |
| Under the speed | the camera's speed limit in a red ring, cruise control and its set speed |
| Under the gear | coolant, the four tyre pressures |
| Under the map | the board computer's average consumption (l/100 km), the trip, a bar a km for the last 20 km |
| Corners | fuel (left) and oil temperature (right), as in M view |
| Sport only | turbo and a small G-meter at the top |

The lit band follows the drive mode: blue in Comfort (`g20`), orange in Sport (`g20_sport`), teal in Eco Pro (`g20_eco`).
The map shows in the oval window with **Show Waze map inside the theme** on (on by default here) and Maps on cluster
running.

## Data it adds to Cluster Themes

All read-only, all optional (a car that doesn't offer one shows nothing there):

- `KombiIF.statusBordcomputerAverage` (trip 1's average, tenths of l/100 km) and `statusBordcomputerTravelData`
  (`wayPassed`, the trip km). The chart takes the average once a whole km and keeps the last 20 in
  `<data>/consumption.json`; a trip set back to 0 starts it again. It is the average's trend, not each km's own
  consumption (the car doesn't send that to apps as far as we know).
- `DisplayDataServer2.functionalLibraryData.ldmSetSpeed`: cruise control's set speed and whether it regulates.
- `de.bmw.dass.TrafficSignRecognition` (broadcast): `presentClassLimitSpeed` in 5 km/h steps, held 2 minutes.

## Status

Checked on the bench only (`node bench/server.js g20_cluster`), with demo data. **Not tried in a car yet.** The first
run should be parked. The layouts are made by `design/gen_g20.py`; edit that and run it again.

## Credits

Cluster Themes and M view: bimmer-lab and Asksket (MIT, see NOTICE). Service names for the trip computer, cruise
control and the speed limit as documented by ALMSTRA/idv7lol and vucko-adv/apps (Zeiger).
