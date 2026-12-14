# Basic flowsheet for the exam question "Isobutane from n-butane" (draft, Dec 2026). Few details on purpose.
W,H=900,360
K="#123"; D="#0f5c74"; B="#1d8db0"; F="#d9eef5"; G="#555"
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#123"/></marker>'
'<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1d8db0"/></marker></defs>',
f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="18" fill="#ffffff" stroke="#c8d2d8" stroke-width="3"/>']
y=170
o.append(f'<g stroke="{K}" stroke-width="2.2" fill="none">')
for pts in [f"108,{y} 146,{y}",            # feed -> pump
            f"174,{y} 254,{y}",            # pump -> heater (via recycle point 215)
            f"290,{y} 340,{y}",            # heater -> reactor
            f"500,{y} 542,{y}",            # reactor -> cooler
            f"578,{y} 612,{y}",            # cooler -> valve
            f"652,{y} 700,{y}",            # valve -> column
            "728,72 728,46 800,46",        # distillate
            "728,300 728,322 800,322"]:    # bottoms
    o.append(f'<polyline points="{pts}" marker-end="url(#a)"/>')
o.append('</g>')
# optional recycle, dashed
o.append(f'<polyline points="760,322 760,346 215,346 215,{y+6}" fill="none" stroke="{B}" stroke-width="2" stroke-dasharray="7 5" marker-end="url(#b)"/>')
o.append(f'<text x="470" y="339" text-anchor="middle" font-size="12.5" fill="{B}" font-style="italic">recycle (question 8)</text>')
o.append(f'<circle cx="215" cy="{y}" r="5" fill="{K}"/>')
def lab(x,yy,t,bold=True,anchor="middle"):
    o.append(f'<text x="{x}" y="{yy}" text-anchor="{anchor}" font-size="{14 if bold else 12.5}" {"font-weight=\"bold\" " if bold else ""}fill="{K if bold else G}">{t}</text>')
# pump
o.append(f'<circle cx="160" cy="{y}" r="14" fill="{F}" stroke="{D}" stroke-width="2"/><polygon points="153,{y+7} 160,{y-8} 167,{y+7}" fill="{D}"/>')
lab(160,y+38,"Pump")
# heater
o.append(f'<circle cx="272" cy="{y}" r="18" fill="{F}" stroke="{D}" stroke-width="2"/><polyline points="258,{y+10} 268,{y-10} 276,{y+10} 286,{y-10}" fill="none" stroke="{D}" stroke-width="2"/>')
lab(272,y+42,"Heater")
# RPlug: horizontal tube
o.append(f'<rect x="340" y="{y-24}" width="160" height="48" rx="24" fill="{F}" stroke="{D}" stroke-width="2"/>')
for xx in range(370,480,22):
    o.append(f'<line x1="{xx}" y1="{y-24}" x2="{xx-14}" y2="{y+24}" stroke="{D}" stroke-width="1" opacity="0.45"/>')
lab(420,y+50,"Reactor (RPlug)")
# cooler
o.append(f'<circle cx="560" cy="{y}" r="18" fill="{F}" stroke="{D}" stroke-width="2"/><polyline points="546,{y+10} 556,{y-10} 564,{y+10} 574,{y-10}" fill="none" stroke="{D}" stroke-width="2"/>')
lab(560,y+42,"Cooler")
# valve
o.append(f'<polygon points="612,{y-12} 632,{y} 612,{y+12}" fill="{F}" stroke="{D}" stroke-width="2"/><polygon points="652,{y-12} 632,{y} 652,{y+12}" fill="{F}" stroke="{D}" stroke-width="2"/>')
lab(632,y+36,"Valve")
# column
o.append(f'<rect x="700" y="72" width="56" height="228" rx="22" fill="{F}" stroke="{D}" stroke-width="2"/>')
for yy in range(98,290,22):
    o.append(f'<line x1="706" y1="{yy}" x2="750" y2="{yy}" stroke="{D}" stroke-width="1" opacity="0.5"/>')
lab(780,190,"Column",anchor="start")
def tag(x,yy,t,w):
    o.append(f'<rect x="{x-w/2}" y="{yy-12}" width="{w}" height="24" rx="4" fill="#ffffff" stroke="{K}"/><text x="{x}" y="{yy+5}" text-anchor="middle" font-size="14" fill="{K}">{t}</text>')
tag(66,y,"FEED",76); tag(844,46,"DIST",76); tag(844,322,"BOTTOMS",96)
o.append('</svg>')
open('figure-exam-isom.svg','w').write('\n'.join(o))
