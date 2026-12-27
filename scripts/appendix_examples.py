"""Four short, numerical entries into the technical appendices.

Replace a section's opening outline with a worked picture. In the reader,
retain the outline with the calculation. In class it remains the alternative
view on that slide. There are no new sections, frames or lab prerequisites.
"""
from html import escape

from learning_art import (
    BLUE, GREEN, GRID, INK, MINT, MUTED, PAPER, PEACH, READINGS, RUST, SKY, read_figure,
)
from python_walkthrough import articles, explain_lines, inline, paint, printed
from slide_titles import Tree
from visual_cases import Comparison


def average_cost():
    d = Comparison('average-cost', 'Choose the chance of a stockout', 259)
    d.label(300, 31, '20 equally likely cases  ·  loss in CU', 24)
    for missing in [3, 1]:
        risk = 5 * missing
        cost = missing * 6
        alt = (f'Each of twenty squares has a one-in-twenty chance. '
               f'{missing} {"squares show" if missing > 1 else "square shows"} a loss of 6 CU, '
               f'{20 - missing} show zero. The expected loss is {cost/20:.2f} CU per product-day.')
        caption = ('A 15% risk gives 0.90 CU on average. One day still costs either 0 or 6 CU.'
                   if missing == 3 else
                   'At 5% risk the average falls to 0.30 CU. Each stockout still costs 6 CU.')
        with d.option('risk-' + str(risk), f'{risk}% risk', alt, caption):
            for i in range(20):
                x = 12 + (i % 10) * 58
                y = 50 + (i // 10) * 60
                loss = i < missing
                d.box(x, y, 51, 50, PEACH if loss else PAPER, 6, RUST if loss else GRID, 2)
                d.label(x+25.5, y+34, 6 if loss else 0, 26, RUST if loss else MUTED)
            d.band(12, 187, 217, f'{missing} × 6 = {cost} CU', PEACH, RUST, 24, 55)
            d.arrow(244, 215, 289, 215, MUTED, 3, 13)
            d.band(305, 187, 283, f'{cost} ÷ 20 = {cost/20:.2f} CU', MINT, GREEN, 24, 55)
    return d


def target_spread():
    d = Comparison('target-spread', 'Compare the original and calibrated rules', 313)

    def position(rate):
        return 99 + (rate - 6) * 46

    d.label(39, 30, 'Rule', 22)
    d.label(position(10), 30, 'Target 10%', 23, GREEN)
    d.label(543, 30, 'Mean', 22)
    for k, y in enumerate([74, 134, 194]):
        d.label(39, y+8, 'ABC'[k], 24, [BLUE, GREEN, RUST][k])
        d.line(85, y, 481, y, GRID, 1.5)
    for v in range(6, 15):
        x = position(v)
        if v == 10:
            d.line(x, 42, x, 231, GREEN, 3, '7 6')
        else:
            d.line(x, 52, x, 231, GRID, 1.2, '2 8')
        d.line(x, 228, x, 237, MUTED, 2)
        d.label(x, 264, v, 23, GREEN if v == 10 else MUTED)
    d.line(85, 228, 481, 228, MUTED)
    d.label(283, 301, 'Possible estimates (%)', 23)
    for adjust in [0, 3]:
        low, high = 12-adjust, 14-adjust
        alt = (f'True rate 10%. A gives 6 or 14%, averaging 10%. B gives 9 or 11%, averaging 10%. '
               f'C gives {low} or {high}%, averaging {13-adjust}%. Each value in a row has probability one half.')
        caption = ('B and C have the same spread. C averages 3 points above the target.'
                   if not adjust else
                   'Subtract 3 points from both C readings. The centre moves but the spread stays the same.')
        with d.option('calibrated' if adjust else 'original', 'C minus 3 points' if adjust else 'Original rules',
                      alt, caption):
            for i, (left, right, color) in enumerate([(6, 14, BLUE), (9, 11, GREEN), (low, high, RUST)]):
                y = 74+60*i
                d.line(position(left), y, position(right), y, color, 4)
                for rate in (left, right):
                    if i == 2:
                        d.square(position(rate), y, 20, color)
                    else:
                        d.dot(position(rate), y, 11, color, PAPER, 2)
                d.band(498, y-21, 90, f'{(left+right)//2}%', (SKY, MINT, PEACH)[i], color, 23, 42)
    return d


def log_middle():
    d = Comparison('log-middle', 'Choose two equally likely rates', 284)
    d.label(300, 30, 'Original scale  ·  add equal points', 23, BLUE)
    d.label(300, 172, 'Log scale  ·  use equal ratios', 23, GREEN)
    for key, low, high in [('wide', 4, 16), ('close', 6.4, 10)]:
        avg = (low + high) / 2
        middle = (low * high) ** .5
        add, ratio = (high-low) / 2, middle / low
        alt = (f'From {low}% to {high}%, adding {add:g} percentage points twice gives a midpoint of '
               f'{avg:g}%. Multiplying by {ratio:g} twice gives a midpoint of {middle:g}%.')
        caption = ('The log midpoint gives 8%. Equal exposure at 4% and 16% gives a 10% average.'
                   if low == 4 else
                   'At 6.4% and 10%, the log midpoint still gives 8%. The ordinary average is now 8.2%.')
        with d.option(key, f'{low}% and {high}%', alt, caption):
            for y, centre, step, fill, color in [(95, avg, f'+{add:g}', SKY, BLUE),
                                                 (237, middle, f'×{ratio:g}', MINT, GREEN)]:
                for x, number in [(61, low), (300, centre), (539, high)]:
                    d.box(x-52, y-29, 104, 58, fill if x == 300 else PAPER, 9, color, 2)
                    d.label(x, y+9, f'{number:g}%', 26, color if x == 300 else INK)
                for x in [181, 419]:
                    d.arrow(x-53, y+6, x+53, y+6, color, 3, 14)
                    d.label(x, y-9, step, 24, color)
    return d


def paired_slopes():
    d = Comparison('paired-slopes', 'Change how the two estimates move across fits', 292)
    for x, word, color in [(35, 'Fit', INK), (100, 'Base', GREEN), (194, 'Extra', RUST),
                           (395, 'City slope', INK), (551, 'Sum', INK)]:
        d.label(x, 31, word, 22, color)
    d.line(10, 46, 590, 46)
    d.label(300, 281, 'Percentage points per extra day', 21, MUTED)
    for key, label, extras, caption in [
        ('offset', 'Offset', [1, 1, 0, 0], 'When the extra falls as the base rises, every city slope here is 2.'),
        ('independent', 'All pairs', [1, 0, 1, 0], 'All four combinations occur. The city slopes average 2 but range from 1 to 3.'),
        ('together', 'Together', [0, 0, 1, 1], 'When both rise together, half the city slopes are 1 and half are 3. The mean is still 2.'),
    ]:
        bases = [1, 1, 2, 2]
        pairs = list(zip(bases, extras))
        alt = ('Base plus extra gives the city slope in points per day. Four equally likely fits. '
               + '. '.join(f'{a} plus {b} gives {a+b}' for a,b in pairs) + '.')
        with d.option(key, label, alt, caption):
            for i, (a,b) in enumerate(pairs):
                y = 74+i*49
                d.label(35, y+8, 'ABCD'[i], 22, MUTED)
                d.label(100, y+8, a, 25, GREEN)
                d.label(146, y+8, '+', 23, MUTED)
                d.label(194, y+8, b, 25, RUST)
                d.arrow(227, y, 253, y, MUTED, 2.5, 11)
                for j in range(3):
                    color = GREEN if j < a else RUST if j < a+b else GRID
                    # Split unit blocks identify the size even in monochrome.
                    d.box(272+j*82, y-15, 77, 30, color if j<a+b else PAPER, 3, color, 1.5)
                    if a <= j < a+b:
                        for off in range(4,62,14):
                            d.line(272+j*82+off, y+12, 272+j*82+off+12, y-12, PAPER, 2.5)
                d.label(551, y+8, a+b, 25)
    return d


OPENERS = {
    2: ('probability', average_cost),
    3: ('inference-details', target_spread),
    4: ('regression-details', log_middle),
    5: ('multiple-regression-details', paired_slopes),
}


def small_python(item):
    """An optional, self-contained calculation for a student who asks why."""
    src = item['snippet']
    notes = articles(item['lines'], src)
    assert len(notes) == len(src.splitlines())
    return (
        '<details class="small-python py-guide"><summary>Try the calculation in Python</summary>'
        '<p>Use a fresh cell. No setup or data files are needed.</p>'
        f'<div class="py-whole">{paint(src)}</div>'
        '<details><summary>Read the Python line by line</summary>'
        f'<dl>{explain_lines(notes, src)}</dl></details>'
        '<details class="small-output"><summary>Compare your output</summary>'
        f'{printed(item["result"])}<p><strong>Change one thing.</strong> {inline(item["try"])}</p>'
        f'<details><summary>Check the change</summary><p>{inline(item["check"])}</p></details>'
        '</details></details>'
    )


def illustrate_opening(n, html):
    if n not in OPENERS:
        return html
    key, draw = OPENERS[n]
    root = Tree(html).root
    section = root.find(lambda e:e.attrs.get('id') == key)
    intro, = (e for e in section.elements() if 'data-slide-outline' in e.attrs)
    outline, = intro.elements()
    assert outline.tag == 'ul'
    d = draw()
    s = READINGS[d.name]
    points = ('<div class="figure-evidence" data-label="key points">'
              + html[outline.start:outline.stop] + '</div>')
    # The picture and the original talk outline travel together in both modes.
    extra = small_python(s)+'<p><strong>Where this leads</strong></p>'+points
    reading = read_figure(d.name, extra, title='Read the figure and try the code')
    card = (
        f'<figure class="lesson-art visual-case appendix-picture" id="visual-{d.name}" data-art="{d.name}" tabindex="-1">'
        f'<p class="case-context">{escape(s["setup"])}</p>'
        f'<p class="case-prompt">{escape(s["question"])}</p>'
        f'<div class="art-canvas">{d.svg()}</div>{d.controls()}'
        f'<figcaption><span class="case-result" role="status" aria-atomic="true">'
        f'{escape(d.choices[0][-1])}</span>{reading}</figcaption></figure>'
        f'<template class="figure-notes"><p><b>Discuss.</b> {escape(s["teach"])}</p>'
        f'<p>{escape(s["setup"])}</p></template>'
    )
    return html[:intro.start] + card + html[intro.stop:]
