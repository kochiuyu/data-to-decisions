"""Illustrate one existing teaching block at a time.

The diagram is also the presentation frame.  Keep the original evidence in
the reading and let instructors bring it back on the very same slide.  Each
target is checked against the authored title before we touch the block.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from html import escape
from statistics import linear_regression

from learning_art import (
    Diagram, INK, GREEN, RUST, BLUE, MUTED, GRID, MINT, PEACH, SKY, PAPER,
    READINGS, read_figure,
)
from slide_titles import Tree


@dataclass(frozen=True)
class Frame:
    section: str
    heading: str
    evidence: str
    draw: object


class Comparison(Diagram):
    """One plot with named alternatives, also usable without a script.

    Build each alternative alongside its caption and image description. The
    reader and presenter select the same marks. The initial plot and all
    numerical comparisons in the reading remain available without scripting.
    """
    def __init__(self, name, instruction, height):
        super().__init__(name, '', height)
        self.instruction = instruction
        self.visible_instruction = False
        self.choices = []

    @contextmanager
    def option(self, key, button, alt, caption):
        assert all(key != value[0] for value in self.choices)
        if not self.choices:
            self.alt = alt
        hidden = ' style="display:none"' if self.choices else ''
        self.choices.append((key, button, alt, caption))
        self.parts.append(f'<g data-scene="{escape(key)}"{hidden}>')
        yield
        self.parts.append('</g>')

    def controls(self, *, source_lines=None):
        assert len(self.choices) >= 2
        items = []
        for i, (key, label, alt, caption) in enumerate(self.choices):
            source = f' data-source-line="{source_lines[key]}"' if source_lines else ''
            items.append(f'<button type="button" data-choice="{escape(key)}"{source} '
                         f'aria-pressed="{str(i == 0).lower()}" data-description="{escape(alt)}" '
                         f'data-caption="{escape(caption)}">{escape(label)}</button>')
        title = (f'<span aria-hidden="true">{escape(self.instruction)}</span>'
                 if self.visible_instruction else '')
        return (f'<div class="case-choices" role="group" hidden style="--choices:{len(items)}" '
                f'aria-label="{escape(self.instruction)}">{title}{"".join(items)}</div>')


def reshape_keys():
    """Group four original records into two rows without aggregating a count."""
    d = Diagram(
        'reshape-keys',
        'S001 records 18 then 9 stockout product-days. S002 records 12 then 9. '
        'Moving the week numbers to column headings keeps all four counts. '
        'The outlined 9 belongs to S001 in week 2. The total stays at 48.', 353,
    )
    d.label(138, 34, 'Weeks in rows', 26, BLUE, weight=700)
    d.label(460, 34, 'Weeks in columns', 26, GREEN, weight=700)
    for start, fill, ink, headings in (
            (7, SKY, BLUE, [(56, 'Store'), (142, 'Week'), (226, 'Count')]),
            (329, MINT, GREEN, [(378, 'Store'), (467, 'Wk 1'), (550, 'Wk 2')])):
        d.box(start, 51, 264, 46, fill, 6)
        for x, text in headings:
            d.label(x, 82, text, 24, ink)

    for i, (store, a, b) in enumerate([('S001', 18, 9), ('S002', 12, 9)]):
        mid = 147 + 98*i
        d.parts.append(f'<g data-store="{store}">')
        for j, count in enumerate((a, b)):
            y = mid - 24 + j*48
            selected = (i, j) == (0, 1)
            if selected:
                d.box(9, y-21, 259, 42, MINT, 6, GREEN, 2.5)
            for x, value in [(56, store), (142, j+1), (226, count)]:
                d.label(x, y+9, value, 25, GREEN if selected else INK,
                        weight=700 if selected else 500)
            d.line(274, y, 285, y, MUTED, 2)
        d.line(285, mid-24, 285, mid+24, MUTED, 2)
        d.arrow(285, mid, 322, mid, MUTED, 2.7, 11)
        if i == 0:
            d.box(518, mid-23, 64, 46, MINT, 6, GREEN, 2.5)
        for x, value in [(378, store), (467, a), (550, b)]:
            selected = i == 0 and x == 550
            d.label(x, mid+9, value, 25, GREEN if selected else INK,
                    weight=700 if selected else 500)
        d.parts.append('</g>')
    for start, stop in [(9, 267), (331, 590)]:
        d.line(start, 196, stop, 196)
    d.line(9, 300, 591, 300)
    d.label(300, 337, 'Both count 48 stockout product-days', 25, INK)
    return d, 'Each arrow groups one store’s reports. The two 9s belong to different stores, so both stay in the week 2 column.'


def two_starts():
    """A tree with a second grouping across its two inner leaves."""
    d = Diagram(
        'two-starts',
        'Of 150 stores, 79 wait four or five days and 71 wait two or three. '
        'A rate above 15% occurs in 28 of the 79 and one of the 71. '
        'So 28 of the 29 stores with high rates have long waits. '
        'The two conditional percentages are 35.44% and 96.55%.', 416,
    )
    d.band(193, 5, 214, '150 stores', MINT, INK, 26, 45)
    d.line(300, 50, 300, 64, MUTED, 2.5)
    d.line(148, 64, 452, 64, MUTED, 2.5)
    for x, label, fill, ink in [(148, '79 wait 4–5 days', SKY, BLUE),
                               (452, '71 wait 2–3 days', PAPER, INK)]:
        d.arrow(x, 64, x, 82, MUTED, 2.5, 9)
        d.box(x-137, 84, 274, 46, fill, 7, ink, 1.7)
        d.label(x, 115, label, 25, ink)
        d.line(x, 130, x, 144, MUTED, 2.5)
        d.line(x-74, 144, x+74, 144, MUTED, 2.5)
        for child in (x-74, x+74):
            d.arrow(child, 144, child, 162, MUTED, 2.5, 9)
    for x, count, high in [(74, 51, False), (222, 28, True), (378, 1, True), (526, 70, False)]:
        rate = 'high' if high else 'other'
        d.parts.append(f'<g data-count="{count}" data-rate="{rate}">')
        ink = GREEN if high else MUTED
        d.box(x-63, 165, 126, 80, MINT if high else PAPER, 6,
              GREEN if high else GRID, 2)
        d.label(x, 194, '> 15%' if high else '≤ 15%', 24, ink)
        d.label(x, 232, str(count), 30, ink, weight=700)
        if high:
            d.line(x, 246, x, 259, GREEN, 2.5)
        d.parts.append('</g>')
    d.line(222, 259, 378, 259, GREEN, 2.5)
    d.line(300, 259, 300, 272, GREEN, 2.5)
    d.label(300, 302, '29 stores above 15%', 26, GREEN, weight=700)
    d.line(9, 323, 591, 323)
    d.line(300, 337, 300, 403)
    for x, label, text, ink in [
            (148, 'Among long waits', '28 ÷ 79 ≈ 35.44%', BLUE),
            (452, 'Among high rates', '28 ÷ 29 ≈ 96.55%', GREEN)]:
        d.label(x, 358, label, 24, ink)
        d.label(x, 395, text, 25, ink, weight=700)
    return d, 'The same 28 stores meet both conditions. They make up about a third of the stores waiting four or five days, but nearly all those with a stockout rate above 15%.'


def paired_gaps():
    """Draw paired counts on one common scale, with the signed gap at right."""
    d = Diagram(
        'paired-gaps',
        'Week 16, four stores. From system to audit, the counts are S030, 24 to 21, '
        'S149, 15 to 14, S079, 13 to 26, and S004, 13 to 9. The gaps in stockout '
        'product-days are minus 3, minus 1, plus 13 and minus 4, respectively.', 373,
    )
    d.label(300, 33, 'Stockout product-days in week 16', 26, INK, weight=700)
    d.dot(34, 72, 8, PAPER, BLUE, 3)
    d.label(54, 81, 'System', 25, BLUE, 'start')
    d.square(204, 72, 16, GREEN)
    d.label(224, 81, 'Audit', 25, GREEN, 'start')
    d.label(545, 81, 'Gap', 25, INK)
    d.line(10, 98, 590, 98)
    d.line(490, 104, 490, 322)
    def at(value):
        return 114 + 17.5*(value-8)
    for tick in (10, 15, 20, 25):
        x = at(tick)
        d.line(x, 106, x, 329, GRID, 1.5, '4 6')
        d.label(x, 359, tick, 24, MUTED)
    d.line(at(8), 328, at(28), 328, MUTED, 2)
    pairs = [('S030', 24, 21), ('S149', 15, 14), ('S079', 13, 26), ('S004', 13, 9)]
    for i, (store, system, audit) in enumerate(pairs):
        y = 130 + i*54
        d.parts.append(f'<g data-store="{store}" data-system="{system}" data-audit="{audit}">')
        d.label(8, y+8, store, 24, INK, 'start')
        d.line(at(system), y, at(audit), y, MUTED, 3.5)
        d.dot(at(system), y, 7, PAPER, BLUE, 3)
        d.square(at(audit), y, 15, GREEN)
        for value, ink in [(system, BLUE), (audit, GREEN)]:
            x = at(value) + (32 if value == max(system, audit) else -32)
            d.box(x-17, y-15, 34, 31, PAPER, 0)
            d.label(x, y+8, value, 24, ink)
        gap = f'{audit-system:+d}'.replace('-', '−')
        d.label(545, y+9, gap, 26, GREEN if audit>system else BLUE, weight=700)
        d.parts.append('</g>')
    return d, 'Each line joins two counts for one store. The gap is the audit count minus the system count. Each store has 20 products × 7 days = 140 product-days.'


def moving_store():
    """Hold the surprise relative to the five-store line fixed, then remove it."""
    d = Comparison('moving-store', 'Change the sixth store’s wait and its gap above the original line', 376)
    waits = [1, 2, 3, 4, 5]
    rates = [6, 8, 10, 12, 14]
    base = linear_regression(waits, rates)

    def x(days):
        return 64 + 60*(days-1)

    def y(percent):
        return 290 - 10*percent

    d.label(211, 31, 'Stockout rate (%)', 25, INK, weight=700)
    for tick in range(0, 25, 6):
        d.line(53, y(tick), 378, y(tick), GRID if tick else MUTED, 1.7)
        d.label(39, y(tick)+8, tick, 24, MUTED, 'end')
    for day in range(1, 7):
        d.label(x(day), 322, day, 24, MUTED)
    d.label(209, 360, 'Delivery time (days)', 25, INK)
    d.line(391, 13, 391, 357)
    d.label(496, 32, 'Slope', 26, INK, weight=700)
    d.label(496, 64, 'points per day', 23, MUTED)
    for v, n, ink, dash in [(101, 5, BLUE, '8 7'), (184, 6, GREEN, '')]:
        d.line(409, v, 452, v, ink, 4, dash)
        d.label(466, v+8, f'{n} stores', 24, ink, 'start')
    d.label(495, 152, f'{base.slope:.2f}', 34, BLUE, weight=700)
    d.line(407, 254, 584, 254)
    d.square(420, 282, 17, RUST)
    d.label(439, 290, 'New store', 24, RUST, 'start')
    cases = [
        ('middle', '3 days, +6', 3, 16,
         'At the average wait of three days, the line rises one point. Its slope stays at 2.00 points per day.'),
        ('edge', '6 days, +6', 6, 22,
         'At six days, the same six-point gap tilts the line. The slope rises to 2.86 points per day.'),
        ('on-line', '6 days, +0', 6, 16,
         'The sixth store now lies on the original line. Both lines have the same slope of 2.00 points per day.'),
    ]
    for key, label, days, rate, caption in cases:
        fit = linear_regression(waits+[days], rates+[rate])
        old = base.intercept + base.slope*days
        gap = rate - old
        alt = (f'Illustration. Five stores have rates of 6, 8, 10, 12 and 14 percent at waits '
               f'of 1 to 5 days. Add a store at {days} days and {rate} percent. The slope '
               f'goes from 2.00 to {fit.slope:.2f} percentage points per day.')
        with d.option(key, label, alt, caption):
            d.parts.append(f'<g data-days="{days}" data-rate="{rate}">')
            d.line(x(1), y(fit.intercept + fit.slope), x(6), y(fit.intercept + 6*fit.slope), GREEN, 5)
            d.line(x(1), y(6), x(6), y(16), BLUE, 3.2, '9 7')
            if gap:
                d.line(x(days), y(rate), x(days), y(old), RUST, 3, '3 6')
                d.label(x(days)-17, y(rate)+23, f'+{gap:g}', 24, RUST, 'end', halo=True)
            for day, value in zip(waits, rates):
                d.dot(x(day), y(value), 8, BLUE, PAPER)
            d.box(x(days)-10, y(rate)-10, 20, 20, RUST, 1, PAPER, 2)
            d.label(495, 235, f'{fit.slope:.2f}', 34, GREEN, weight=700)
            d.label(495, 326, f'{days} days · {rate}%', 24, RUST, weight=700)
            d.label(495, 360, f'{gap:g} points above' if gap else 'On the line', 23, RUST)
            d.parts.append('</g>')
    return d, d.choices[0][-1]


def remaining_variation():
    """Use areas of equal height to encode shares. SE spans share a second scale."""
    d = Diagram(
        'remaining-variation',
        'Three examples with the same total variation in delivery time. Other '
        'inputs explain 0%, 75% or 96%. The shares left are 100%, 25% and 4%. '
        'The standard error of the delivery slope is multiplied by 1, 2 and 5.', 353)
    d.label(177, 32, 'Delivery time', 27, INK, weight=700)
    d.label(177, 65, 'Share of variation', 24, MUTED)
    d.line(355, 8, 355, 341)
    d.label(475, 32, 'Slope', 27, INK, weight=700)
    d.label(475, 65, 'Standard error', 24, MUTED)
    for i, percent in enumerate([0, 75, 96]):
        y = 103 + i*90
        left = 100-percent
        multiple = (100/left)**.5
        d.parts.append(f'<g data-explained="{percent}">')
        d.box(12, y-15, 325, 30, SKY, 0, BLUE, 1.2)
        d.box(12, y-15, 325*left/100, 30, GREEN, 0)
        d.label(12, y+49, f'{left}% left', 24, GREEN, 'start', 700)
        d.label(337, y+49, f'{percent}% explained', 23, BLUE, 'end')
        half = 20*multiple
        d.line(475-half, y, 475+half, y, RUST, 4)
        for x in [475-half, 475+half]:
            d.line(x, y-11, x, y+11, RUST, 3)
        d.label(475, y+49, f'×{multiple:g}', 27, RUST, weight=700)
        d.parts.append('</g>')
    return d, ('With 25% left, the estimated slope varies twice as much across samples, '
               'measured by its standard error. Assume the same total spread and independent errors of constant variance.')


def forecast_handoff():
    """Connect the three time windows to a change of input for just one store."""
    d = Diagram(
        'forecast-handoff',
        'Choose on 900 validation rows, refit on 1,650 earlier rows, then test '
        'on 450 later rows. For S001, 8.571% helps forecast 13.032% for week 14. '
        'The actual rate of 12.857% becomes an input for week 15. Its forecast '
        'is 10.650% and the actual is 12.143%. The equation stays fixed.', 358)
    for i, (label, weeks, rows, fill, ink) in enumerate([
            ('Validate', '8–13', 900, PEACH, RUST),
            ('Refit once', '3–13', 1650, MINT, GREEN),
            ('Test', '14–16', 450, SKY, BLUE)]):
        x = 93 + i*207
        d.parts.append(f'<g data-stage="{i}">')
        d.box(x-86, 6, 172, 111, fill)
        d.label(x, 37, label, 25, ink, weight=700)
        d.label(x, 71, 'Weeks '+weeks, 23, ink)
        d.label(x, 102, f'{rows:,} rows', 24, ink)
        if i != 2:
            d.arrow(x+91, 62, x+117, 62, MUTED, 3.2, 12)
        d.parts.append('</g>')
    d.label(300, 154, 'S001 · same equation both weeks', 26, INK, weight=700)
    for x, label in zip([52, 178, 343, 518], ['Week', 'Prior rate', 'Forecast', 'Actual']):
        d.label(x, 195, label, 24, MUTED)
    d.line(11, 208, 589, 208)
    d.line(431, 173, 431, 250, MUTED, 1.8, '5 6')
    d.line(431, 306, 431, 349, MUTED, 1.8, '5 6')
    for week, y, prior, forecast, actual in [
            (14, 244, 8.571, 13.032, 12.857), (15, 336, 12.857, 10.650, 12.143)]:
        d.parts.append(f'<g data-week="{week}">')
        if week == 14:
            d.box(446, y-26, 144, 36, MINT, 6, GREEN)
        else:
            d.box(106, y-26, 144, 36, MINT, 6, GREEN)
        d.label(52, y, str(week), 25, INK)
        d.label(178, y, f'{prior:.3f}%', 25, GREEN if week==15 else INK, weight=700)
        d.label(343, y, f'{forecast:.3f}%', 25, BLUE, weight=700)
        d.label(518, y, f'{actual:.3f}%', 25, GREEN if week==14 else INK, weight=700)
        d.parts.append('</g>')
    d.line(518, 257, 518, 282, GREEN, 3)
    d.line(518, 282, 178, 282, GREEN, 3)
    d.arrow(178, 282, 178, 307, GREEN, 3, 12)
    d.box(220, 266, 259, 30, PAPER, 0)
    d.label(349, 290, 'Next week’s input', 23, GREEN)
    return d, ('Update the inputs each week. Across 450 forecasts the model’s error (RMSE) is '
               '2.963 points, versus 3.880 for always predicting the training mean of 12.57%.')


def pilot_units():
    d = Diagram(
        'pilot-units',
        'Fifty stores are assigned once, 25 to usual operation and 25 to the '
        'alert offer. Eight weekly reports sit inside each store. Each group '
        'has 200 reports and contributes 25 store averages.', 350,
    )
    for arm, (name, fill, ink) in enumerate([
        ('Usual operation', SKY, BLUE), ('Alert offer', MINT, GREEN)
    ]):
        mid = 148 + 304 * arm
        d.label(mid, 32, name, 26, ink, weight=700)
        d.label(mid, 67, '25 stores', 25, MUTED)
        for i in range(25):
            x, y = mid - 108 + (i % 5) * 54, 98 + (i // 5) * 35
            d.parts.append(f'<g data-arm="{arm}" data-reports="8">')
            d.box(x-23, y-14, 46, 28, fill, 5, ink, 1.3)
            for j in range(8):
                d.dot(x-14.25+(j % 4)*9.5, y-4.7+(j // 4)*9.4, 3.1, ink)
            d.parts.append('</g>')
        d.label(mid, 285, '200 reports', 25, ink)
    d.line(300, 9, 300, 287)
    d.line(14, 300, 586, 300)
    d.box(24, 315, 38, 23, PAPER, 4, INK, 2.2)
    d.label(78, 336, 'One store', 25, INK, 'start')
    d.dot(257, 328, 6, INK)
    d.label(277, 336, 'One weekly report', 25, INK, 'start')
    return d, 'The lottery assigned stores. Average the eight weeks inside each box before comparing the two groups.'


def path_switches():
    """Place the separator on a distinct track so it never changes an arrow."""
    d = Diagram(
        'path-switches',
        'Visits C cause queues A and sales B. Sales and delay D can trigger a '
        'flag E. With no controls the only path is blocked at E. Fix E and '
        'the path opens. Fix C as well and the path is blocked at C.', 363)
    positions = dict(A=195, C=285, B=375, E=465, D=555)
    d.label(76, 33, 'Hold fixed', 24, MUTED, weight=700)
    for x, name in zip(positions.values(), ['Queue', 'Visits', 'Sales', 'Flag', 'Delay']):
        d.label(x, 33, name, 23, INK)
    d.line(152, 47, 152, 349)
    for i, (control, barrier, description) in enumerate([
            ('', 'E', 'None'), ('E', '', 'Flag (E)'), ('EC', 'C', 'E and C')]):
        y = 86 + i*104
        status = RUST if barrier else GREEN
        d.parts.append(f'<g data-held="{control}" data-block="{barrier}">')
        d.line(7, y-40, 593, y-40)
        d.label(76, y+6, description, 23, BLUE if control else INK)
        d.label(76, y+51, 'Blocked' if barrier else 'Open', 24, status, weight=700)
        for node, x in positions.items():
            if node in control:
                d.box(x-22, y-22, 44, 44, BLUE, 3)
            else:
                d.dot(x, y, 22, PAPER, MUTED, 2)
            d.label(x, y+9, node, 26, PAPER if node in control else INK, weight=700)
        for a, b in [('C','A'), ('C','B'), ('B','E'), ('D','E')]:
            direction = 1 if positions[a] < positions[b] else -1
            d.arrow(positions[a]+direction*26, y, positions[b]-direction*26, y, INK, 3, 12)
        track = y+43
        if barrier:
            x = positions[barrier]
            d.line(195, track, x-17, track, status, 3.5)
            d.line(x+17, track, 555, track, status, 3.5)
            d.line(x-9, track-9, x+9, track+9, status, 4)
            d.line(x-9, track+9, x+9, track-9, status, 4)
        else:
            d.line(195, track, 555, track, status, 4)
        d.parts.append('</g>')
    return d, ('Squares mark what we hold fixed. Comparing only flagged stores opens the path at E. '
               'Also requiring the same number of visits blocks it at C.')


def shrinking_pool():
    """Give each adopter the same horizontal position throughout the comparison."""
    d = Diagram(
        'shrinking-pool',
        'Of 26 adopters, 20 have a comparison store with the same delivery time '
        'and city status. Six drop out. Seven more, including S062, have no match '
        'in the same baseline-rate band. Only 13 of the 26 remain.', 365)
    # Order is for tracking across rows, never a ranking of stores or outcomes.
    both = [54, 69, 70, 72, 76, 80, 82, 83, 91, 92, 94, 99, 100]
    first = [56, 62, 63, 66, 86, 88, 89]
    neither = [53, 74, 79, 84, 90, 98]
    adopters = both + first + neither
    tracked = 25 + 22*adopters.index(62)
    for i, (label, count) in enumerate([
            ('All adopters', len(adopters)),
            ('Match wait and location', len(both)+len(first)),
            ('Also match starting-rate band', len(both))]):
        y = 71 + 102*i
        d.parts.append(f'<g data-rule="{i}">')
        d.label(15, y-36, label, 25, INK, 'start', 700)
        d.label(585, y-36, f'{count} of 26', 26, GREEN, 'end', 700)
        for j, store in enumerate(adopters):
            x = 25 + 22*j
            state = 'kept' if j < count else 'prior' if i == 2 and store in neither else 'lost'
            d.parts.append(f'<g data-store="S{store:03d}" data-state="{state}">')
            if store == 62:
                d.box(x-10, y-17, 20, 34, SKY, 5, BLUE, 2)
            if state == 'kept':
                d.dot(x, y, 7.2, GREEN)
            elif state == 'lost':
                d.line(x-6, y-6, x+6, y+6, RUST, 3.5)
                d.line(x-6, y+6, x+6, y-6, RUST, 3.5)
            else:
                d.line(x-5, y, x+5, y, MUTED, 2.5)
            d.parts.append('</g>')
        if i < 2:
            d.line(12, y+28, 588, y+28)
        d.parts.append('</g>')
    d.arrow(tracked, 322, tracked, 297, BLUE, 3, 11)
    d.label(300, 350, 'S062 loses all five controls', 25, BLUE, weight=700)
    return d, ('A cross marks an adopter losing its last match. All six stores waiting five days '
               'adopted alerts, so none has a control. The extra rule excludes seven more.')


def same_adopters():
    """The middle and final estimates use exactly the same adopters."""
    d = Diagram(
        'same-adopters',
        'Estimated stockout reduction in percentage points. Matching on wait and city '
        'gives 2.562 for 20 adopters. Keeping that rule but averaging only the 13 '
        'adopters eligible under both rules gives 2.825. Adding the starting-rate '
        'band for those same 13 lowers the estimate to 2.796.', 374)
    d.label(300, 33, 'Estimated drop · percentage points', 25, INK, weight=700)
    d.box(240, 51, 347, 309, SKY, 10)
    for i in range(5):
        y = 270 - i*50
        d.label(60, y+8, f'{2.5 + i/10:.1f}', 23, MUTED, 'end')
        # Keep the grid clear of the numbers, including when printed in grey.
        gap = {0: 145, 4: 329}.get(i)
        segments = [(76, gap-49), (gap+49, 575)] if gap else [(76, 575)]
        for start, end in segments:
            d.line(start, y, end, y, GRID, 1.6, '5 6')
    rows = [(145, 2.562053571428571, '20 adopters', 'Wait + city'),
            (329, 2.824862637362637, '13 adopters', 'Wait + city'),
            (503, 2.795673076923077, 'Same 13', 'Add band')]
    y = [270 - (value-2.5)*500 for x,value,_,_ in rows]
    for j in range(2):
        x, u = rows[j][0], rows[j+1][0]
        d.line(x, y[j], u, y[j+1], MUTED, 4)
    for j,(x,value,sample,rule) in enumerate(rows):
        ink = BLUE if j<2 else RUST
        d.parts.append(f'<g data-stage="{j}">')
        if j<2:
            d.dot(x, y[j], 10, ink, PAPER, 2)
        else:
            d.box(x-10, y[j]-10, 20, 20, ink, 1, PAPER, 2)
        d.label(x, y[j]+36 if j==0 else y[j]-18, f'{value:.3f}', 27, ink, weight=700, halo=True)
        d.label(x, 310, sample, 24, INK, weight=700)
        d.label(x, 343, rule, 24, ink)
        d.parts.append('</g>')
    return d, ('The circles compare two groups under one rule. The last two marks compare '
               'two rules for the same 13 stores. Which change raised the estimate?')


def partner_change():
    """Compare only information known before the rollout, on a common scale."""
    from lesson9_depth import evidence
    from retail_case import nearest_score_match
    env = evidence()
    stores = env['l9_v'][['store_id','urban','logit','offer']]
    controls = stores[stores.offer==0]
    adopters = stores[stores.offer==1]
    original = dict(env['l9_ps_pairs'])
    limit = env['l9_caliper']
    candidates = {}
    revised = {}
    for i, row in adopters.iterrows():
        possible = controls[controls.urban==row.urban]
        j = nearest_score_match(possible,row.logit)
        candidates[i] = j
        if abs(stores.loc[j,'logit']-row.logit) <= limit:
            revised[i] = j
    assert (len(adopters),len(controls),len(original),len(revised))==(26,24,19,18)
    assert revised.keys() <= original.keys()
    assert sum(original[i]!=j for i,j in revised.items())==8
    assert {stores.loc[i,'store_id'] for i in original.keys()-revised.keys()}=={'S088'}
    def location(index):
        return 'in city' if stores.loc[index,'urban'] else 'outside city'
    def name(index):
        return stores.loc[index,'store_id']
    def gap(a,b):
        return abs(stores.loc[a,'logit']-stores.loc[b,'logit'])
    d = Comparison('partner-change','Follow one adopter before and after the location rule',357)
    def x(value):
        return 32+536*value/.20
    for store, caption in [
            ('S056','S059 has the closer score but is in the city. S064 is outside the city like S056 and its gap is within the limit.'),
            ('S062','S071 qualifies by a narrow margin. Rounding only the limit to 0.17 would reject a gap of 0.17026. Keep full precision when choosing pairs.'),
            ('S088','S077 is outside the city. Even the closest city control, S052, is beyond the limit. S088 loses its match.')]:
        i, = adopters.index[adopters.store_id==store]
        a,b = original[i],candidates[i]
        assert stores.loc[a,'urban']!=stores.loc[i,'urban']==stores.loc[b,'urban']
        assert 0 <= gap(i,a) < gap(i,b) < .2
        passed = i in revised
        decision = f'{name(b)} replaces {name(a)}' if passed else f'No eligible match for {store}'
        description = (f'{store}, {location(i)}. Of all 24 controls the closest is {name(a)}, '
                       f'{location(a)}, with a log odds gap of {gap(i,a):.5f}. Requiring the same city '
                       f'status gives {name(b)}, {location(b)}, with a gap of {gap(i,b):.5f}. '
                       f'The limit is {limit:.5f}. {decision}.')
        with d.option(store.lower(),store,description,caption):
            d.label(300,34,f'{store} {location(i)} · gap in log odds',26,INK,weight=700)
            for y,rule,j in [(110,'All 24',a),(211,'City rule',b)]:
                delta = gap(i,j)
                keeps = delta<=limit
                ink = GREEN if keeps else RUST
                d.parts.append(f'<g data-control="{name(j)}" data-gap="{delta}" data-keep="{int(keeps)}">')
                d.label(22,y-31,f'{rule} · {name(j)} {location(j)}',24,INK,'start')
                d.label(578,y-31,f'{delta:.5f}',25,ink,'end',700)
                d.line(x(0),y,x(.2),y,GRID,3)
                d.line(x(.1),y-9,x(.1),y+9,MUTED,2)
                d.line(x(limit),y-19,x(limit),y+19,BLUE,2.8,'5 4')
                d.line(x(0),y,x(delta),y,ink,5)
                d.line(x(delta),y-13,x(delta),y+13,ink,4)
                d.parts.append('</g>')
            d.label(x(0),266,'0',24,MUTED)
            d.label(x(.1),266,'0.10',24,MUTED)
            d.label(x(limit),266,f'Limit {limit:.5f}',24,BLUE,weight=700)
            d.band(40,292,520,decision,MINT if passed else PEACH,GREEN if passed else RUST,26,54)
    return d, d.choices[0][-1]


def competing_savings():
    """Hold the comparison-adjusted change constant and vary its explanation."""
    d = Comparison('competing-savings', 'Staffing gain (percentage points)', 327)
    d.visible_instruction = True
    # 1,284 product-days in 25 stores over eight weeks, 140 per store-week.
    observed = 100*1284/(25*8*140)
    value = 140*.01*6
    cost = 20
    threshold = cost/value
    x0, width = 18, 564
    marker = x0 + width*threshold/observed
    d.label(300, 32, f'{observed:.3f} percentage points to explain', 25, INK, weight=700)
    d.label(300, 166, f'{threshold:.3f} points cover the cost', 24, INK)
    d.line(12, 184, 588, 184)
    d.label(300, 218, 'Currency units per adopter-week', 24, MUTED)
    d.label(94, 260, 'Gross saving', 24, INK)
    d.label(297, 260, 'Cost', 24, INK)
    d.label(497, 260, 'Net saving', 24, INK)
    d.label(191, 308, '−', 28, MUTED)
    d.label(297, 309, f'{cost:.2f}', 29, INK)
    d.label(400, 308, '=', 28, MUTED)
    cases = [
        ('alone', '0', 0, 'If alerts explain the entire gain, the estimated net saving is 18.52 currency units per adopter each week.'),
        ('staff', '1', 1, 'A one-point staffing gain leaves 3.586 points for alerts. That covers the cost, with 10.12 currency units left.'),
        ('near', '2.20', 2.2, 'The strip looks level with the marker. Use the unrounded numbers. At 2.20 points the saving is still 0.04 currency units.'),
        ('loss', '2.50', 2.5, 'At 2.50 points for staffing, the alert share falls short. The estimated saving becomes a loss of 2.48 currency units.'),
    ]
    for key, label, shock, caption in cases:
        left = observed-shock
        gross, net = value*left, value*left-cost
        signed = f'{net:+.2f}'.replace('-', '−')
        alt = (f'Assume {shock:g} percentage points from staffing and {left:.3f} from alerts. '
               f'Break-even needs {threshold:.3f} points. Gross saving {gross:.2f} less '
               f'cost {cost} gives {signed} currency units per adopter-week.')
        with d.option(key, label, alt, caption):
            d.label(x0, 74, f'Alerts  {left:.3f}', 25, GREEN, 'start', 700)
            d.label(x0+width, 74, f'Staffing  {shock:.3f}', 25, BLUE, 'end', 700)
            d.box(x0, 89, width, 32, SKY, 1, BLUE, 1.4)
            d.box(x0, 89, width*left/observed, 32, GREEN, 1)
            d.line(marker, 82, marker, 132, PAPER, 7)
            d.line(marker, 82, marker, 132, INK, 3.5)
            d.label(94, 309, f'{gross:.2f}', 29, INK, weight=700)
            fill, ink = (MINT, GREEN) if net >= 0 else (PEACH, RUST)
            d.band(419, 273, 156, signed, fill, ink, 29, 51)
    return d, d.choices[0][-1]


def return_to_usual():
    """A separate counterexample. Both lines meet at precisely the same endpoint."""
    d = Diagram(
        'return-to-usual',
        'A separate example with no alerts. Selected stores fall from 18 to 14 '
        'percent. Comparison stores rise from 10 to 14 percent. The signed '
        'difference in changes is negative eight points despite no treatment.', 344)
    d.label(300, 32, 'Stockout rates · neither group gets alerts', 24, INK, weight=700)
    d.label(230, 81, 'Before', 25, MUTED)
    d.label(499, 81, 'After', 25, MUTED)
    d.line(202, 213, 499, 213, GRID, 2.4, '4 7')
    for i, (name, rate, ink, dash) in enumerate([
            ('Selected', 18, RUST, ''), ('Others', 10, BLUE, '10 8')]):
        y = 213 - (rate-14)*24
        gap = f'{14-rate:+d}'.replace('-', '−')
        d.parts.append(f'<g data-before="{rate}">')
        d.line(230, y, 499, 213, ink, 4.5, dash)
        if i:
            d.square(230, y, 19, ink)
        else:
            d.dot(230, y, 10, ink)
        d.label(12, y+8, name, 23, ink, 'start')
        d.label(205, y+9, f'{rate}%', 26, ink, 'end', 700)
        d.label(389, y+(-1 if not i else 1)*5, f'{gap} points', 24, ink)
        d.parts.append('</g>')
    d.dot(499, 213, 11, GREEN, PAPER)
    d.label(523, 222, '14%', 26, GREEN, 'start', 700)
    d.label(300, 198, 'Usual rate', 23, MUTED)
    return d, ('The selected stores fall four points while the others rise four. '
               'The apparent eight-point benefit comes entirely from when we chose the groups.')


CASES = {
    1: (
        Frame("theory-method",
              "Store and week keep each count in the right cell",
              "list", reshape_keys),
    ),
    2: (
        Frame("association",
              "Reversing the question changes the group we count",
              "table", two_starts),
    ),
    3: (
        Frame("paired-analysis",
              "The audit needs the same store in the same week",
              "table", paired_gaps),
    ),
    4: (
        Frame("residual-patterns",
              "A large error need not tilt the line",
              "table", moving_store),
    ),
    5: (
        Frame("theory-foundations",
              "Overlapping predictors make a slope less precise",
              "table", remaining_variation),
    ),
    6: (
        Frame("interpret",
              "A result from week 14 can inform the week 15 forecast",
              "table", forecast_handoff),
    ),
    7: (
        Frame("read-data",
              "The lottery assigned 50 stores, each with eight reports",
              "table", pilot_units),
    ),
    8: (
        Frame("combined-paths",
              "Selecting flagged stores can link queues and delays",
              "table", path_switches),
    ),
    9: (
        Frame("exact-matching",
              "Matching on wait and location leaves 20 of 26 adopters",
              "table", shrinking_pool),
        Frame("exact-matching",
              "Adding five-point baseline bands leaves thirteen comparable adopters",
              "formula", same_adopters),
        Frame("reasoning-worked",
              "Requiring the same city status reduces 19 pairs to 18",
              "table", partner_change),
    ),
    10: (
        Frame("sensitivity",
              "Extra staff could explain part of the saving",
              "formula", competing_savings),
        Frame("reasoning-worked",
              "A return to normal can mimic an alert effect",
              "table", return_to_usual),
    ),
}


def paired_precision():
    """Both lines use zero to one percentage point, even if the text wraps."""
    parts = ['<div class="paired-precision"><p><strong>Standard error of the mean '
             'gap, in percentage points</strong></p>']
    for name, se, formula in [
        ('Ignore the pairs', .860, '√[(3.440² + 3.221²) ÷ 30]'),
        ('Keep the pairs', .598, '3.273 ÷ √30'),
    ]:
        parts.append(f'<p class="precision-pair"><b>{name}</b><b>{se:.3f}</b></p>'
                     f'<span class="precision-scale" aria-hidden="true">'
                     f'<span style="width:{100*se:.1f}%"></span></span>'
                     f'<p class="precision-formula">{formula}</p>')
    parts.append('<p>Both scales run from zero to one point. The top calculation '
                 'uses two standard deviations, one for each source. The bottom '
                 'one uses the standard deviation of the 30 gaps. Pairing helps '
                 'here because the readings tend to rise together. If they moved '
                 'in opposite directions, the ordering could reverse.</p></div>')
    return ''.join(parts)


def wrap_figure(n, diagram, caption, evidence, kind):
    """A self-contained figure, with the source evidence in its reading."""
    key = diagram.name
    story = READINGS[key]
    label = {'table': 'table', 'list': 'key points', 'formula': 'formula'}[kind]
    original = (f'<div class="figure-evidence" data-label="{label}">'
                f'{evidence}</div>')
    step, text = story['python']
    target = f'lesson-{n}-appendix.html#python-{step}'
    link = f'<p class="figure-to-code"><a href="{target}">{escape(text)} →</a></p>'
    if 'practice' in story:
        from diagram_practice import practice_cell
        link = practice_cell(n, key, story['practice']) + link
    reading = read_figure(key, link, title=f'Read the figure and {label}', evidence=original,
                          after_work=paired_precision() if key == 'paired-gaps' else '')
    controls = ''
    result = escape(caption)
    if isinstance(diagram, Comparison):
        assert diagram.choices[0][-1] == caption
        controls = diagram.controls()
        result = f'<span class="case-result" role="status" aria-atomic="true">{result}</span>'
    return (f'<figure class="lesson-art visual-case" data-art="{key}" id="visual-{key}" tabindex="-1">'
            f'<p class="case-context">{escape(story["setup"])}</p>'
            f'<p class="case-prompt">{escape(story["question"])}</p>'
            f'<div class="art-canvas">{diagram.svg()}</div>{controls}'
            f'<figcaption>{result}{reading}<a class="case-back" href="#quick-practice">← Back to your exercise</a>'
            f'</figcaption></figure>'
            f'<template class="figure-notes"><p><b>Discuss.</b> {escape(story["teach"])}</p></template>')


def illustrate(n, html):
    """Preserve every key and frame count. Never replace a neighbouring example."""
    if n not in CASES:
        return html
    root = Tree(html).root
    edits = []
    for target in CASES[n]:
        section = root.find(lambda t: t.attrs.get('id') == target.section)
        assert section, (n, target.section)
        matches = [t for t in section.walk() if t.has('teaching-block')
                   and t.attrs.get('data-presentation-title') == target.heading]
        assert len(matches) == 1, (n, target.heading)
        visual = matches[0].find(lambda t: t.has('teaching-visual'))
        old, = visual.elements()
        # The page shell typesets the original calculation after this pass.
        assert {'table': old.has('table-scroll'), 'list': old.tag == 'ul',
                'formula': old.has('calculation')}[target.evidence], target.heading
        if target.evidence == 'table':
            body = old.find(lambda t: t.tag == 'tbody')
            assert 1 <= len(body.elements()) <= 6, 'Keep multi-slide tables intact'
        chart, caption = target.draw()
        replacement = wrap_figure(n, chart, caption, html[old.start:old.stop], target.evidence)
        edits.append((old.start, old.stop, replacement))
    for start, stop, replacement in sorted(edits, reverse=True):
        html = html[:start] + replacement + html[stop:]
    return html
