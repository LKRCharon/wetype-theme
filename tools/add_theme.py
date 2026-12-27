"""Validate a data-only Issue submission and build a reviewed theme locally."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTE = ROOT / 'themes/theme-palettes.js'
FIELDS = ('main','dark','light','bright','deep','pale','voice')
RESERVED = {'systemaccent','svgcounts','constructor','prototype','tostring','valueof'}


def luminance(color):
    rgb = [c / 255 for c in bytes.fromhex(color[1:])]
    return sum(w * (c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)
               for w, c in zip((.2126, .7152, .0722), rgb))


def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)))
    return (y+.05)/(x+.05)


def expand(recipe):
    if not isinstance(recipe, dict) or set(recipe) != {'id', *FIELDS}:
        raise ValueError('Expected only id and seven color roles')
    name = recipe['id']
    if not isinstance(name, str) or not re.fullmatch('[a-z][a-zA-Z0-9]{2,23}', name) or name.lower() in RESERVED:
        raise ValueError('Invalid theme id')
    for key in FIELDS:
        if not isinstance(recipe[key], str) or not re.fullmatch('#[0-9a-fA-F]{6}', recipe[key]):
            raise ValueError('Invalid color: '+key)
    main, dark, light, bright, deep, pale, voice = (recipe[k].upper() for k in FIELDS)
    for color in (main, dark):
        if contrast(color, '#FFFFFF') < 4.5 or contrast(color, '#151515') < 3:
            raise ValueError('Check white text and dark surroundings: '+color)
    if not luminance(pale) > luminance(light) > luminance(bright) > luminance(main) > luminance(deep):
        raise ValueError('Expected pale > light > bright > main > deep in luminance')
    if voice[1:3] not in ('00','FF') or voice == deep:
        raise ValueError('Voice start needs a 00 or FF red channel and a distinct end')
    if set((main, dark, light, bright, deep, pale, voice)) & {'#23C891','#00B176','#00A86F','#16AC66','#2AE59F','#1AC785','#00D48E','#E8F7F0'}:
        raise ValueError('Reserved source color')
    # Encode the checked seven-character literal, never accept machine words from JSON.
    raw = main.encode('ascii') + bytes(1)
    fragments = []
    for i, opcode in enumerate((0xd2800000,0xf2a00000,0xf2c00000,0xf2e00000)):
        word = opcode | (int.from_bytes(raw[2*i:2*i+2], 'little') << 5)
        fragments.append(word.to_bytes(4, 'little').hex())
    return dict(label=re.sub('([A-Z])',r' \1',name).title(), description=name,
        appearanceSelectedBackground=main, appearanceSelectedForeground='#FFFFFF',
        appearanceSelectedBackgroundDark=dark, nativeMenuArm64=fragments,
        nativeCandidate=main,nativeAccent=main,nativeVoiceAccentLight=light,nativeVoiceAccent=main,
        voiceGradient=[voice,deep],voiceTopRed=int(voice[1:3],16),
        buttonGradient=[main,deep],deviceGradientStart=main,deviceGradientEnd=deep,
        hotwordGradientStart=light,devicePreviewStart=light,phoneDownloadStart=main,
        appearance=[light,bright,main,deep],phonePreview=[light,bright,main,deep],
        toolbarPreview=[light,bright,main,deep],settingsLight=light,settingsAccent=main,
        settingsAccentDark=dark,settingsButton=main,paleBackground=pale,
        namedColors=dict(candidate=main,candidateAlt=main,candidateDark=dark,background=pale,accent=main),
        svgMap={'#2AE59F':light,'#23C891':main,'#00B176':main,'#1AC785':bright,'#16AC66':main},
        connectIcon=main)


def add(recipe, path=PALETTE):
    theme = expand(recipe)
    source = path.read_text(encoding='utf-8')
    existing = json.loads(source.split('=',1)[1].strip()[:-1])
    name = recipe['id']
    if name.lower() in {k.lower() for k in existing}:
        raise ValueError('Theme already exists')
    marker = '  "svgCounts":'
    if source.count(marker) != 1:
        raise ValueError('Unexpected palette layout')
    entry = json.dumps({name:theme},indent=2,ensure_ascii=True)[2:-2]
    updated = source.replace(marker,entry+',\n'+marker)
    assert json.loads(updated.split('=',1)[1].strip()[:-1])[name] == theme
    path.write_text(updated, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('recipe', type=Path)
    parser.add_argument('--write',action='store_true',help='add to this source checkout')
    args=parser.parse_args()
    if args.recipe.stat().st_size > 2048:
        parser.error('Maximum JSON size is 2 KiB')
    recipe=json.loads(args.recipe.read_text(encoding='utf-8'))
    expand(recipe)
    if args.write:
        add(recipe)
    print('Added' if args.write else 'Validated',recipe['id'])
