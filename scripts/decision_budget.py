"""Compare three distinct study targets on a common monetary scale."""
import io
import json
from contextlib import redirect_stdout
from python_walkthrough import ROOT, articles, explain_lines, paint, printed

STUDIES=('Pilot offers','Voluntary study','Later adopters')
BILLS={
    20: ('20 CU for service and holding',
         'At the pilot estimate the weekly gain is 9.28 CU. Yet the low end is a loss of 0.22 CU. '
         'The voluntary model just clears zero by 0.09 CU at its lower end. Try adding the review.'),
    24: ('20 CU plus 4 CU for a weekly review',
         'Compared with the 20 CU bill, each dot and both ends move left by 4 CU. Only the later adopters’ interval stays above zero. '
         'That result depends on what would have happened to those adopters without alerts.'),
    35: ('35 CU in total per active store-week',
         'The rollout dot still shows a gain, but its interval now includes a loss. '
         'In the voluntary study even the high end falls short of the bill.'),
}


def targets(results):
    return [[row[k] for k in (field,'low','high')] for row,field in (
        (results[7]['effect'],'value'),
        (results[9],'estimate'),
        (results[10]['effect'],'value'))]


def money(amount):
    return f'{amount:,.2f}'.replace('-', '−')


def bars(rows,cost):
    # Identical scales across all scenarios, zero at 40% on the −20 to 30 scale.
    html=[]
    for study,(mean,lower,upper) in zip(STUDIES,rows,strict=True):
        m,a,b=(8.4*x-cost for x in (mean,lower,upper))
        assert -20<=a<m<b<=30 and a!=0 and b!=0
        verdict='Includes losses and gains' if a<0<b else ('Entire interval above zero' if a>0 else 'Entire interval below zero')
        html.append(f'<li><div class="money-target"><b>{study}</b><span>{money(m)} CU</span></div>'
                    '<div class="money-track" aria-hidden="true">'
                    f'<i style="left:{2*(a+20):.6f}%;width:{2*(b-a):.6f}%"></i>'
                    f'<b style="left:{2*(m+20):.6f}%"></b></div>'
                    f'<div class="money-read"><span>{money(a)} to {money(b)} CU</span>'
                    f'<span>{verdict}</span></div></li>')
    return ''.join(html)


def computation(rows):
    ex=json.loads((ROOT/'content/python/budget.json').read_text(encoding='utf-8'))
    code=ex['code']
    assert code.count('weekly_cost = 24')==1
    for cost in BILLS:
        env={}
        with redirect_stdout(io.StringIO()) as buf:
            exec(compile(code.replace('weekly_cost = 24',f'weekly_cost = {cost}'),'<weekly bill>','exec'),env)
        if cost==24:
            assert buf.getvalue().rstrip()==ex['expected']
        assert list(env['names'])==['Pilot','Voluntary','Rollout']
        assert env['net'].shape==(3,3)
        for exact,source,net in zip(rows,env['points'],env['net'],strict=True):
            for x,y,z in zip(exact,source,net,strict=True):
                assert round(x,6)==y and round(8.4*x-cost,2)==round(float(z),2)
    notes=articles(ex['lines'],code)
    return ('<details class="py-guide budget-cell"><summary>Calculate all three intervals in Python</summary>'
            '<p>Run this in a new cell with NumPy installed. The starting bill is 24 CU. '
            'Track the first row by hand. A reduction of 3.485714 points is worth '
            '3.485714 × 8.40 ≈ 29.28 CU. Deduct 24 CU to get 5.28 CU. '
            'What happens to the lower end of the interval?</p>'
            f'<div class="py-whole">{paint(code)}</div>'
            '<details><summary>Read each line</summary><dl>'
            f'{explain_lines(notes,code)}</dl></details>'
            '<details><summary>Compare the result for 24 CU</summary>'
            f'{printed(ex["expected"])}'
            '<p>2.355195 × 8.40 − 24 ≈ −4.22 CU. The lower limit is negative even though the pilot’s '
            'estimated reduction and both of its limits are positive. '
            'Change only the bill to 20 CU. Which study flips from False to True?</p>'
            '<details><summary>Check your prediction</summary>'
            '<p>The voluntary model moves from −3.91 CU to +0.09 CU at the lower end. '
            'The pilot still falls short by 0.22 CU. The rollout was already above zero.</p></details>'
            '</details></details>')


def costs(results):
    rows=targets(results)
    choices=[]
    panels=[]
    for amount,(title,read) in BILLS.items():
        selected=' checked' if amount==20 else ''
        choices.append(f'<input id="bill-{amount}" type="radio" name="bill" value="{amount}"{selected}>'
                       f'<label for="bill-{amount}">{amount} CU</label>')
        panels.append(f'<div class="money-panel money-{amount}"><p><strong>{title}</strong></p>'
            '<div class="money-axis" aria-hidden="true"><span>−20</span><span>0</span><span>+30 CU</span></div>'
            f'<ul>{bars(rows,amount)}</ul><p>{read}</p></div>')
    return ('<details class="bill-check" id="budget-intervals">'
            '<summary>Can fewer shortages still mean a loss?</summary>'
            '<p>Each bar gives a 95% interval for <b>average net savings per store-week</b>. '
            'The dot marks the estimate. To the left of zero the chain loses money. '
            'To the right it saves money.</p>'
            '<p>Assume full activation, a fixed weekly bill and 6 currency units (CU) per avoided stockout '
            'product-day. One percentage point is worth 140 ÷ 100 × 6 = 8.40 CU. '
            'Which intervals stay above zero if the bill rises?</p>'
            '<fieldset class="money-grid"><legend>Choose the total weekly bill</legend>'
            +''.join(choices)+'<div class="money-plots" aria-live="polite" aria-atomic="true">'
            +''.join(panels)+'</div></fieldset>'
            '<details><summary>Why keep the three studies separate?</summary>'
            '<p><b>Pilot.</b> The lottery compares the original offer groups. '
            'Here all 25 offered stores activated. With partial take-up, compare actual costs by original assignment.</p>'
            '<p><b>Voluntary study.</b> The model predicts outcomes under both policies for all 50 stores. '
            'Every store with a five-day delivery time adopted, so a prediction without alerts there needs extrapolation.</p>'
            '<p><b>Rollout.</b> The estimate concerns the 25 later adopters. It assumes their rate would have '
            'changed like the comparison group’s rate without alerts. A separate staffing improvement could violate that assumption.</p>'
            '<p>These ranges reflect sampling uncertainty under each study’s assumptions. They leave prices fixed. '
            'Before using a row to plan expansion, explain why the next stores resemble its target group.</p>'
            '</details>'+computation(rows)+'</details>')
