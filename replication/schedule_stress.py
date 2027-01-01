"""Two mechanical sensitivity exercises. Neither records nor predicts listening."""
from collections import Counter
from datetime import timedelta
from pathlib import Path
from fractions import Fraction
import argparse
from replicate import inputs, write_table

def date_set(day, n=14):
    return {day+timedelta(days=j) for j in range(-n, n+1) if j}

def shifts(anchors):
    other = {k:date_set(d) for k,d in anchors.items() if k!='Hong Kong'}
    for offset in (-7,0,7,14,21):
        focal = anchors['Hong Kong'] + timedelta(days=offset)
        use = date_set(focal)
        freq = Counter(d for group in [*other.values(),use] for d in group)
        yield dict(shift_days=offset, hong_kong_anchor_pt=focal, 
                   after_midnight_shared=len(other['After Midnight'] & use),
                   malaysia_shared=len(other['Malaysia'] & use),
                   all_shared_dates=sum(v>=2 for v in freq.values()),
                   scenario='booked' if offset == 0 else 'hypothetical')

def weights(anchors):
    am, hk = anchors['After Midnight'], anchors['Hong Kong']
    focus = sorted(date_set(am) & date_set(hk))
    for d in focus:
        sign_a = 1 if d>am else -1
        sign_h = 1 if d>hk else -1
        yield dict(date_pt=d,after_midnight_weight=str(Fraction(sign_a,14)),
                   hong_kong_weight=str(Fraction(sign_h,14)),
                   difference_weight=str(Fraction(sign_a-sign_h,14)))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    dest=parser.parse_args().out
    dest.mkdir(parents=True, exist_ok=True)
    anchors,_=inputs()
    write_table(dest/'calendar_stress.csv',list(shifts(anchors)))
    write_table(dest/'contrast_weights.csv',list(weights(anchors)))
