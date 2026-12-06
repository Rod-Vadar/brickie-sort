"""Generate the exact brick diagrams included with the project."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path('images')
OUT.mkdir(exist_ok=True)

def text(x, y, value, size=16, color='#253746', anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(value)}</text>'

def bricks(x, bottom, heights, w=21, h=9, gap=5, color='#bd6953', highlight=()):
    result = []
    for col, height in enumerate(heights):
        for row in range(height):
            fill = '#e59b4b' if (col, row) in highlight else color
            result.append(f'<rect class="brick" x="{x+col*(w+gap)}" y="{bottom-(row+1)*h}" width="{w}" height="{h-1}" rx="1" fill="{fill}"/>')
    return ''.join(result)

def svg(name, title, subtitle, content, height=440):
    body = f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(subtitle)}</desc>
<rect width="960" height="{height}" rx="18" fill="#f9f6f0"/><g font-family="Arial, sans-serif">
{text(38, 45, title, 27)}{text(38, 73, subtitle, 15, '#536878')}{content}</g></svg>'''
    (OUT / name).write_text(body, encoding='utf-8')

def labels(xs, y, values):
    return ''.join(text(x, y, str(v), 15, anchor='middle') for x, v in zip(xs, values))

def stack_panel(x, bottom, heights, w=32, h=9, gap=12):
    return bricks(x, bottom, heights, w, h, gap) + labels([x+i*(w+gap)+w/2 for i in range(len(heights))], bottom+22, heights)

# Every panel depicting an actual 87-brick state has one rect per brick.
odd = [1,3,5,7,9,11,13,15,17]
pile = [4,7,10,12,11,13,10,9,7,4]
assert sum(pile) == 87
svg('brickie_hero.svg', 'Brickie Sort', 'Modern cryptography. Ancient tools. Just bricks.',
    bricks(105,345,pile,22,16,3) + text(380,240,'→',64,'#58798a') + bricks(530,345,[29,29,29],38,8,5) + text(110,380,'A pile',18) + text(530,380,'A rectangle',18))
svg('brickie_87_pile.svg','An unknown pile','For this example, the pile contains 87 bricks.',
    bricks(220,365,pile,32,20,4) + text(650,245,'87 bricks',28))
svg('brickie_87_initial_stacks.svg','Build consecutive odd stacks','81 bricks in stacks, 6 loose: 81 + 6 = 87.',
    stack_panel(72,350,odd,30,13,8) + bricks(620,350,[3,3],30,13,8,color='#668fa0') + text(620,270,'6 loose',18) + text(72,402,'Stack heights',16))
svg('brickie_87_recycling_step1.svg','Recycle the smallest stack','The one-brick stack returns to the loose pile: 6 → 7.',
    text(55,120,'BEFORE',17) + stack_panel(55,335,odd,19,10,5) + bricks(300,335,[3,3],19,10,5,color='#668fa0') + text(300,365,'6 loose',15) +
    text(433,245,'→',55,'#58798a') + text(530,120,'AFTER',17) + stack_panel(530,335,odd[1:],19,10,5) + bricks(755,335,[4,3],19,10,5,color='#668fa0') + text(755,365,'7 loose',15))
# Before: remaining stacks total 65, loose 22; after: new 19 stack and loose 3.
svg('brickie_87_recycling_step2.svg','Build when enough bricks are loose','After recycling 1, 3, 5 and 7, the 22 loose bricks can build stack 19.',
    text(50,115,'BEFORE BUILDING',17) + stack_panel(50,350,[9,11,13,15,17],21,11,5) + bricks(225,350,[11,11],21,11,5,color='#668fa0') + text(225,375,'22 loose',15) +
    text(420,245,'→',55,'#58798a') + text(530,115,'AFTER BUILDING',17) + stack_panel(530,350,[9,11,13,15,17,19],21,11,5) + bricks(730,350,[3],21,11,5,color='#668fa0') + text(730,375,'3 loose',15))
svg('brickie_87_final_sequence.svg','The final odd stacks','27 + 29 + 31 = 87; no bricks are loose.',
    stack_panel(240,370,[27,29,31],70,9,24) + text(620,255,'All 87 bricks',24) + text(620,285,'are in stacks.',18))
svg('brickie_87_equalised_wall.svg','From odd stacks to a wall','Move the two highlighted bricks from the tallest stack to the shortest.',
    text(65,115,'BEFORE',17) + bricks(100,370,[27,29,31],42,8,15,highlight=((2,29),(2,30))) + labels([121,178,235],393,[27,29,31]) +
    text(360,260,'→',65,'#58798a') + text(520,115,'AFTER',17) + bricks(550,370,[29,29,29],42,8,2,highlight=((0,27),(0,28))) + labels([571,615,659],393,[29,29,29]) + text(740,235,'87 = 3 × 29',21) + text(740,266,'3 stacks',16) + text(740,290,'Average height: 29',16))
square = []
for y in range(16):
    for x in range(16):
        fill = '#bd6953' if x < 13 and y < 13 else '#e59b4b'
        square.append(f'<rect class="unit" x="{100+x*17}" y="{112+y*17}" width="16" height="16" fill="{fill}"/>')
svg('brickie_87_squares.svg','A difference of squares','The highlighted border has 87 unit squares.', ''.join(square) + text(500,175,'13² = 169',24) + text(500,215,'16² = 256',24) + text(500,255,'169 + 87 = 256',24))
svg('brickie_87_overview.svg','The whole journey','Each stage contains 87 bricks; arrows summarise the moves.',
    text(55,130,'1  PILE',17) + bricks(55,315,pile,9,9,1) + text(170,240,'→',35,'#58798a') +
    text(220,130,'2  ODD STACKS',17) + bricks(220,315,odd,9,9,2) + bricks(330,315,[3,3],9,9,2,color='#668fa0') + text(220,345,'81 + 6 loose',14) +
    text(390,240,'→',35,'#58798a') + text(435,130,'3  RECYCLE',17) + text(435,230,'Smallest stacks',15) + text(435,252,'return to the pile',15) +
    text(570,240,'→',35,'#58798a') + text(620,130,'4  FINAL',17) + bricks(620,315,[27,29,31],17,6,4) + text(620,345,'27 + 29 + 31',14) +
    text(705,240,'→',35,'#58798a') + text(755,130,'5  WALL',17) + bricks(755,315,[29,29,29],17,6,1) + text(755,345,'3 × 29',14))
