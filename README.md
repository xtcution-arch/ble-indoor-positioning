# Bluetooth indoor positioning

A reconstruction inspired by an undergraduate project. The original source and measurements are unavailable. This small Python simulation uses no physical devices.

Run `python3 position.py` from this directory with Python 3.9 or later. It writes track.csv with the true position and two estimates for every scan.

Four simulated beacons cover a 12-metre corridor. Each metre has a reference fingerprint averaged over 60 scans. The test walk uses fresh noise, pauses at the end and returns. Weighted KNN uses three neighbours. A separate Bayesian filter combines the RSSI likelihood with a Markov motion model.

On this one synthetic walk, mean absolute error was 0.568 m for KNN and 0.522 m for the filter. The filter knows the simulated noise level and speed limit. These figures do not measure real indoor accuracy. A useful next test would vary the walking speed and drop one beacon.
