"""Recompute reported groups from de-identified, per-question counts."""
import csv
import math
from pathlib import Path
from statistics import mean

def summarize(rows):
    def total(key):
        return sum(int(row[key]) for row in rows)
    times=sorted(float(row['seconds']) for row in rows)
    return (f"{total('passed')}/{len(rows)}", f"{total('supported')}/{total('citations')}",
            round(mean(times),2),round(times[math.ceil(.9*len(times))-1],2),total('requests'))

if __name__=='__main__':
    with Path(__file__).with_name('evaluation.csv').open(encoding='utf-8-sig') as f:
        data=list(csv.DictReader(f))
    for version in ('baseline','revised','new_questions'):
        group=[r for r in data if r['version']==version]
        print(version,*summarize(group))
        if version!='new_questions':
            print('experience only',*summarize([r for r in group if r['topic']=='experience']))
