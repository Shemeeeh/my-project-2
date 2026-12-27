#!/usr/bin/env python3
"""Merges art/lang/*.json ({"pl_pl": {...}, "en_us": {...}}) into the game's language files and reports gaps."""
import glob, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); out = {'pl_pl': {}, 'en_us': {}}
for f in sorted(glob.glob(R + '/art/lang/*.json')):
    for lang, d in json.load(open(f, encoding='utf-8')).items():
        for k, v in d.items():
            if k in out[lang] and out[lang][k] != v: print('defined twice:', k, os.path.basename(f))
            out[lang][k] = v
for k in sorted(set(out['pl_pl']) ^ set(out['en_us'])): print('only in one language:', k)
os.makedirs(R + '/src/main/resources/assets/niskowoda/lang', exist_ok=True)
for lang, d in out.items(): json.dump(dict(sorted(d.items())), open(f'{R}/src/main/resources/assets/niskowoda/lang/{lang}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out['pl_pl']), 'texts')
