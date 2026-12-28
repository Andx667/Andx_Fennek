"""Adds the guns written by build_guns.py to export/manifest.json. python merge_guns.py"""
import json, os
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export'); F = os.path.join(E, 'manifest.json'); m = json.load(open(F))
for g in ('M2', 'MG3', 'MG5', 'GMW'): m['Fennek_' + g] = json.load(open(os.path.join(E, f'manifest_{g}.json')))
json.dump(m, open(F, 'w'), indent=1); print('MANIFEST', len(m))
