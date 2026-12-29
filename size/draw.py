"""Rebuild the four charts from comparisons.csv. Requires Pillow with RAQM, fontTools and Brotli."""
import csv
from functools import lru_cache
import io
import json
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin, features

ROOT = Path(__file__).resolve().parent
BLUE, GREEN, INK, SLATE = '#225C99', '#006451', '#0D323D', '#315660'


@lru_cache(None)
def face(local):
    family = 'vazirmatn-arabic-wght' if local else 'sora-latin-wght'
    f = TTFont(ROOT / 'fonts' / (family + '.woff2'), recalcTimestamp=False)
    f.flavor = None
    data = io.BytesIO()
    f.save(data)
    return data.getvalue(), set(f.getBestCmap())


def render(lang):
    if not features.check('raqm'):
        raise RuntimeError("Pillow needs RAQM for Arabic and Persian")
    d = json.loads((ROOT / 'words.json').read_text(encoding='utf-8'))[lang]
    with (ROOT / 'comparisons.csv').open(encoding='utf-8') as stream:
        values = [r for r in csv.DictReader(stream) if r['role'] == 'included' and r['year'] == '2026']
    names = [r for r in values if r['majority_changes'] == '1']
    names.sort(key=lambda r: -float(r['medium_pct']))
    if len(values) != 26 or [r['geo'] for r in names] != ['BE', 'AT', 'SE', 'LU', 'SI']:
        raise ValueError('Check the country labels and captions')
    for r in names:
        if not (float(r['combined_pct']) < 50 < float(r['medium_pct'])):
            raise ValueError('Check direction')
    S = 2
    rtl = lang in ('fa','ar')
    image = Image.new("RGB", (1480*S, 958*S), "#F2FAF9")
    pen = ImageDraw.Draw(image)

    def xy(x, y):
        return round(S * (1480-x if rtl else x)), round(S*y)

    def box(x1, y1, x2, y2, color, radius=0):
        a,b = xy(x1,y1),xy(x2,y2)
        pen.rounded_rectangle((min(a[0],b[0]),a[1],max(a[0],b[0]),b[1]),radius*S,fill=color)

    def line(x1, y1, x2, y2, color, width=2):
        pen.line((xy(x1,y1),xy(x2,y2)), fill=color,width=width*S)

    def mark(x, y, kind):
        if kind == 'combined':
            a,b = xy(x,y)
            pen.ellipse((a-12*S,b-12*S,a+12*S,b+12*S),fill=BLUE)
        else:
            box(x-11,y-11,x+11,y+11,GREEN,3)

    def text(x, y, msg, sz, weight, width, colour=INK, align='start', latin=False):
        if rtl and not latin: msg=msg.rstrip('.').replace('. ', '، ')
        font,allowed = face(rtl and not latin)
        bad = {a for a in msg if ord(a) not in allowed and ord(a) != 8204}
        if bad:
            raise ValueError((msg,bad))
        direction = 'rtl' if rtl and not latin and not msg[0].isnumeric() else 'ltr'
        for pt in range(sz, int(.78*sz)-1, -1):
            f = ImageFont.truetype(io.BytesIO(font),pt*S)
            f.set_variation_by_axes([weight])
            x0,y0,x1,y1 = pen.textbbox((0,0),msg,font=f,direction=direction)
            if x1-x0 <= S*width:
                break
        else:
            raise ValueError(('Too wide', msg))
        anchor = {'start': int(rtl),'center': .5,'end': int(not rtl)}[align]
        xx,yy = xy(x,y)
        xx -= round(anchor*(x1-x0))
        if not (0 < xx < xx+x1-x0 < image.width and 0 < yy-(y1-y0)/2 < yy+(y1-y0)/2 < image.height):
            raise ValueError('Text outside chart')
        pen.text((xx-x0,yy-(y0+y1)//2),msg,font=f,fill=colour,direction=direction)

    def percent(n):
        return (str(n)+d['percent']).translate(str.maketrans('0123456789.',d['digits']+d['decimal']))

    # The labelled axis spans 30 to 80 percent in five equal intervals.
    scale = lambda rate: 352 + (float(rate)-30)*19.5
    box(0,0,1480,192,'#DDF0FF')
    box(62,38,77,91,GREEN,7)
    text(101,65,d['chart'],52,720,1310)
    text(62,139,d['subtitle'],31,465,1350,SLATE)
    box(40,208,1440,724,'#FFFFFF',29)
    for x,k,title in [(340,'combined','combined'),(865,'medium','mediumband')]:
        mark(x,255,k)
        text(x+28,255,d[title],29,660,440,BLUE if k=='combined' else GREEN)
    for rate in range(30,81,10):
        p = scale(rate)
        text(p,326,percent(rate),25,720 if rate==50 else 460,114,INK if rate==50 else SLATE,'center')
        line(p,357,p,691,'#55727A' if rate==50 else '#DDE8EC',3 if rate==50 else 2)
    for i,r in enumerate(names):
        y = 392+i*67
        text(73,y,d['places'][r['geo']],30,650,245)
        u,v = (scale(r[k + '_pct']) for k in ('combined','medium'))
        line(u,y,v,y,'#85B2BF',6)
        for x,key,colour,sgn in [(u,'combined',BLUE,-1),(v,'medium',GREEN,1)]:
            mark(x,y,key)
            box(x+sgn*20 if sgn>0 else x-124,y-20,x+124 if sgn>0 else x-20,y+20,'#FFFFFF')
            text(x+sgn*23,y,percent(r[key+'_pct']),26,680,108,colour,'end' if sgn==-1 else 'start')
    text(63,770,d['note'],30,660,1355)
    text(63,821,d['foot'],27,465,1355,SLATE)
    box(0,864,1480,958,INK)
    text(62,910,d['name'],26,680,346,'#BCF7DC')
    text(438,910,'github.com/ahmadreza-smdi/ai-adoption-gap',20,460,505,'#FFFFFF',latin=True)
    text(1416,910,'Eurostat · isoc_e_aits · 2026',21,480,382,'#E0EFF9','end',True)
    info=PngImagePlugin.PngInfo()
    info.add_text('Author','Ahmadreza Samadi')
    info.add_text('Source','European Union, Eurostat, isoc_e_aits, December 2026')
    info.add_itxt('Title',d['chart'])
    info.add_text('URL','https://github.com/ahmadreza-smdi/ai-adoption-gap/tree/firm-size-v1.0.0/size')
    blob=io.BytesIO()
    image.resize((1480,958),Image.Resampling.LANCZOS).save(blob,format='PNG',pnginfo=info)
    return blob.getvalue()


if __name__ == '__main__':
    if sys.argv[1:] not in (['--check'],['--write']):
        raise SystemExit('Specify --check or --write')
    for lang in ('en','es','fa','ar'):
        path = ROOT / ('adoption-' + lang + '.png')
        content = render(lang)
        if sys.argv[1] == '--check':
            if path.read_bytes() != content:
                raise ValueError('Review the chart and renderer versions: ' + path.name)
        else:
            path.write_bytes(content)
        print(path.name)
