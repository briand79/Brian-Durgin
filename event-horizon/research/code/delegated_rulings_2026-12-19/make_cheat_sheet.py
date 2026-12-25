import pathlib
from PIL import Image, ImageDraw, ImageFont
W,H=1600,1250
img=Image.new("RGB",(W,H),(8,12,32)); dr=ImageDraw.Draw(img)
for i in range(H): dr.line([(0,i),(W,i)],fill=(8+i//18,12+i//22,32+i//10))
bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; reg="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title=ImageFont.truetype(bold,50); sub=ImageFont.truetype(reg,28); head=ImageFont.truetype(bold,32); body=ImageFont.truetype(reg,29); small=ImageFont.truetype(reg,25)
dr.text((70,40),"DELEGATED RULINGS 2026-12-19",font=title,fill=(255,215,90))
dr.text((70,112),"Brian delegated best solution — overturn any line with one word",font=sub,fill=(210,225,255))
dr.line([(70,162),(1530,162)],fill=(255,215,90),width=4)
rows=[
 ("1  34.7 GW = FUSION",["54.03375 GW = 34.7 + 19.33375 crystals, GATE_05 1.489x","neutron 27.799 GW  alpha 6.901 GW  T 5.325 kg/day"]),
 ("2  BLANKET ILLUSTRATIVE, OUT",["PbLi masses not in 3,504.3 t record, no 002 TBR claimed","tritium supply open; ship blanket record untouched"]),
 ("3  DEAD CRYSTAL STAYS IN PLACE",["redistribute to 19 at 1.0176 GW each, ledger held"]),
 ("4  HEAT = RADIATOR ALLOWANCE",["10% waste = 5.403375 GW, about 51,061 m2 at 0.90 / 1200 K","allowance is capacity, not created heat"]),
 ("5  ZERO BARRIER: EVERY SECTOR",["alone never trips; together trips; 3 calm ticks clear","P_t=1[x(1)>1.35 AND x(2)>1.00]  u_t=0 advisory only"]),
]
y=190
for t,lines in rows:
    dr.text((70,y),t,font=head,fill=(255,215,90)); y+=46
    for line in lines:
        dr.text((90,y),line,font=body,fill=(235,240,255)); y+=40
    y+=22
for line in ["Tests 18/18 PASS. Paper/simulation only.","Source open. Manufacturing closed. No video. Nothing posted."]:
    dr.text((70,y),line,font=small,fill=(190,210,240)); y+=36
img.save(pathlib.Path(__file__).resolve().parent/"CHEAT_SHEET_DELEGATED_RULINGS_2026-12-19.png")
