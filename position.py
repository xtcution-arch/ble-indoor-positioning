"""Synthetic corridor experiment. Run with Python 3.9+."""
import csv
import math
import random
from pathlib import Path

BEACONS = (0, 4, 8, 12)
STATES = range(13)


def scan(x, rng):
    # A 1.5 m lateral offset keeps the distance positive at each beacon.
    return tuple(-52 - 20*math.log10(math.hypot(x-b, 1.5)) + rng.gauss(0, 3)
                 for b in BEACONS)


def calibrate(rng):
    table = []
    for x in STATES:
        samples = [scan(x, rng) for _ in range(60)]
        table.append(tuple(sum(values)/len(values) for values in zip(*samples)))
    return table


def locate(sequence, table, k=3):
    belief = [1/len(table)] * len(table)
    for reading in sequence:
        distances = [math.dist(reading, ref) for ref in table]
        nearest = sorted(STATES, key=distances.__getitem__)[:k]
        weights = [1/max(distances[i], 1e-6) for i in nearest]
        raw = sum(i*w for i,w in zip(nearest, weights))/sum(weights)
        # Predict a move of at most one metre. Blocked moves stay in place.
        prior = [0.0]*len(table)
        for i, mass in enumerate(belief):
            for delta, prob in [(-1,.35),(0,.30),(1,.35)]:
                prior[min(12,max(0,i+delta))] += prob*mass
        # Independent beacon noise with standard deviation 3 dB.
        posterior = [p*math.exp(-d*d/18) for p,d in zip(prior, distances)]
        total = sum(posterior)
        belief = [p/total for p in posterior]
        yield raw, sum(i*p for i,p in enumerate(belief))


def main():
    table = calibrate(random.Random(42))
    rng = random.Random(43)
    truth = list(STATES) + [12]*3 + list(range(11,-1,-1))
    predictions = list(locate([scan(x,rng) for x in truth],table))
    assert len(predictions)==len(truth)
    assert all(0 <= x <= 12.000001 for pair in predictions for x in pair)
    with Path('track.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['actual_m','knn_m','markov_m'])
        writer.writerows((x,*pair) for x,pair in zip(truth,predictions))
    for label, series in zip(['KNN','Markov filter'],zip(*predictions)):
        mae = sum(abs(a-b) for a,b in zip(series,truth))/len(truth)
        print(f'Synthetic | {label} MAE: {mae:.3f} m')


if __name__ == '__main__':
    main()
