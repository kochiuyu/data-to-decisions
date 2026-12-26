"""Optional entry points for readers who last studied statistics some time ago."""
from html import escape
from pathlib import Path
import json

# Use different numbers from the independent exercise. Each self-check is optional.
BASICS = {
    1: ('rates and percentages',
        'If the shelf was empty on 3 of 12 checks, the fraction is 3 ÷ 12 = 0.25. Multiplying by 100 gives 25%. Read it as “one check in four”.',
        'What if the shop recorded 6 empty shelves in 24 checks?',
        'The count doubled, but the number of checks doubled too. The rate is still 6 ÷ 24 = 25%.'),
    2: ('choosing a denominator',
        'Imagine 30 orders. Ten include fruit and two of those ten arrive damaged. Circle the ten fruit orders. Once you know your order includes fruit, only that circle is relevant.',
        'How often was a fruit order damaged?',
        'Two of ten, or 20%. The fraction 2 ÷ 30 answers a different question. It counts orders that both included fruit and arrived damaged among all orders.'),
    3: ('square roots',
        'The square root asks which positive number gives the starting value when multiplied by itself. Since 3 × 3 = 9, √9 = 3. In audit planning, the square root applies to the change in sample size.',
        'If a sample grows from 10 to 90 stores, what is the square root of the size multiplier?',
        'The sample is 90 ÷ 10 = 9 times as large and √9 = 3. A rule that divides the old margin by this number would turn 6 points into 2.'),
    4: ('reading a straight line',
        'On a graph, move right to change the input and up to read the predicted outcome. A line starting at 5% and climbing 1 point per day predicts 7% at two days.',
        'If the store reports 9%, does its dot sit above or below the line?',
        'Above, by 9% − 7% = 2 percentage points. An error has a direction as well as a size.'),
    5: ('percentage points',
        'A rate that moves from 8% to 10% rises by 2 percentage points. Relative to its old value it rises by 2 ÷ 8 = 25%. These are two ways of describing the same change.',
        'A second store goes from 12% to 14%. Which increase is larger in points?',
        'Both add 2 points. The second store’s relative increase is smaller because it starts at a higher rate.'),
    6: ('counting across stores',
        'If three stores have empty shelves on Tuesday, there is one calendar day but three store-days with shortages. Count each store once that day even if several products are missing.',
        'The same three stores run out again on Wednesday. How many store-days now?',
        'Six. You have three stores on each of two days. Counting products separately would require more information.'),
    7: ('group averages',
        'Two stores have rates of 6% and 12%. Giving each store one vote gives (6 + 12) ÷ 2 = 9%. If another store joins, it must count in both the total and the number of stores.',
        'What is the new mean if the third rate is 18%?',
        'The three rates sum to 36 points. The mean is 36 ÷ 3 = 12%. Dropping that last store would change which stores the mean describes.'),
    8: ('reading causal arrows',
        'Read A → B as “changing A could affect B”. It is a proposed mechanism. Rain → umbrella use and rain → wet roads can both hold.',
        'Would banning umbrellas dry the road?',
        'No. Rain helps explain both observations. The two arrows start from rain. Neither says that umbrellas make the road wet.'),
    9: ('weighted averages',
        'Suppose two boxes hold 4 and 10 items. With one box of each size the average is 7. With one small box and two large boxes, write one number for every box before dividing.',
        'What is the mean for the three boxes?',
        'It is (4 + 10 + 10) ÷ 3 = 8. Multiplying 10 by its weight of two gives exactly the same sum.'),
    10: ('the sign of a change',
         'If a rate falls from 9% to 6%, the signed change is later minus earlier, or −3 percentage points. Expressed as a reduction, the same result is +3 points.',
         'How would you describe a rise from 6% to 8% using each convention?',
         'The signed change is +2 points. The reduction is −2 points. Keep the same convention when comparing two groups.')
}

METHOD = {
    1: ('the average store and the average check',
        'Store A misses 1 of 4 checks. B misses 1 of 16. The two store rates are 25% and 6.25%. Pick a store with equal chances and the mean of the two rates is 15.625%.',
        'Now pick one of the 20 checks at random. How often is the shelf empty?',
        'Two checks out of 20, so 10%. B contributes 16 of the 20 checks. Using weights of 4 ÷ 20 and 16 ÷ 20 on the two store rates gives the same 10%.'),
    2: ('why covariance can be negative',
        'Compare each value with its own mean. A store 2 days above the average wait and 3 points below the average stockout rate contributes (+2) × (−3) = −6 to the sum of products.',
        'What sign would you get for a wait 1 day below average and a rate 4 points below average?',
        'Positive. The product is (−1) × (−4) = +4. Covariance combines these signed products across rows. Correlation also divides by the two spreads to remove their units.'),
    3: ('standard deviation and standard error',
        'Standard deviation describes how much stores differ. Standard error describes how much the sample mean would vary across repeated samples. For independent draws with a common spread, divide the standard deviation by the square root of the sample size.',
        'If the store rates have a standard deviation of 6 points, what is the standard error of a mean from 36 stores?',
        '6 ÷ √36 = 1 percentage point. A large-sample 95% interval uses roughly 1.96 such steps on each side. Sampling many stores without replacement from a small chain needs a separate adjustment.'),
    4: ('why we square errors',
        'Suppose the observed rates are 6%, 10% and 14%. Predicting 10% every time gives errors −4, 0 and +4 points. Their sum is zero, even though two predictions missed.',
        'Which constant prediction has less squared error, 10% or 12%?',
        'At 10%, the squared errors sum to 16 + 0 + 16 = 32. At 12%, they sum to 36 + 4 + 4 = 44. Least squares chooses the line with the smallest total among the lines we allow.'),
    5: ('uncertainty when adding coefficients',
        'The city slope adds two estimates fitted to the same stores. Their errors may move together. That tendency is measured by covariance. To get the variance of a sum, add both variances and twice the covariance.',
        'The variances are 0.04 and 0.09 and the covariance is −0.02. What is the standard error of the sum?',
        'The variance is 0.04 + 0.09 + 2 × (−0.02) = 0.09. Take its square root to return to 0.30 points per day. Negative covariance offsets some of the uncertainty.'),
    6: ('mean absolute error and RMSE',
        'Suppose the forecast errors are −1 and +3 points. Their average absolute size is (1 + 3) ÷ 2 = 2 points. Root mean squared error (RMSE) squares the misses, averages the squares and takes the square root.',
        'What is RMSE here? What if both misses were 2 points?',
        '√[(1 + 9) ÷ 2] = √5 ≈ 2.24 points. Two misses of 2 give an RMSE of 2. Both forecasts have the same mean absolute error, but the first has a larger single miss.'),
    7: ('why two groups both add uncertainty',
        'Imagine repeating the lottery. Either group’s mean can move. For two independent groups, the variance of the gap is the sum of the two variances of the means. The minus sign disappears when squared.',
        'One mean has a standard error of 0.6 points and the other 0.8. What is the standard error of their difference?',
        '√(0.6² + 0.8²) = √1 = 1 point. If the same stores appear on both sides, the errors can move together. A paired analysis must allow for that link.'),
    8: ('how selection can create an association',
        'A check is flagged if a delivery is late or the shelf is empty. Imagine four equally frequent combinations of late or on time and empty or stocked. Before filtering, half the on-time shelves and half the late shelves are empty.',
        'Among flagged checks, how often is the shelf empty if the delivery was on time?',
        'Always. An on-time check needs an empty shelf to be flagged. A late check gets flagged either way, so only half are empty. Filtering on a common result of both events created a difference that was absent before filtering.'),
    9: ('odds, log odds and matching distance',
        'With a 60% chance of adoption, expect about 60 adopters for every 40 nonadopters. The odds are 60 ÷ 40 = 1.5. The logit is the natural logarithm of the odds. Here ln(1.5) ≈ 0.405.',
        'How far apart are adoption probabilities of 0.50 and 0.60 on the logit scale?',
        'At 0.50 the odds are 1 and ln(1) = 0. The absolute distance is about 0.405. A rule allowing at most 0.20 logit units would reject this pair, even though the probabilities differ by only 0.10.'),
    10: ('turning percentage points into money',
         'One point means one fewer shortage per 100 product-days. With 140 product-days per store-week, one point corresponds to 1.4 fewer shortages on average. Each one is worth 6 currency units (CU).',
         'The alert costs 20 CU per store-week. Would a two-point reduction cover it?',
         'Two points save 2 × 1.4 × 6 = 16.80 CU before cost. Deducting 20 leaves −3.20 CU. Break-even requires 20 ÷ 8.40 ≈ 2.38 points. A fraction of a shortage makes sense as an average across weeks.')
}


def recall_table(item):
    if 'table' not in item:
        return ''
    head, *rows = item['table']
    assert all(len(row)==len(head) for row in rows)
    labels = ''.join(f'<th scope="col">{escape(s)}</th>' for s in head)
    values = ''.join(f'<tr><th scope="row">{escape(row[0])}</th>'
                     + ''.join(f'<td>{escape(s)}</td>' for s in row[1:]) + '</tr>' for row in rows)
    return (f'<table class="recall-table" aria-label="Example for {escape(item["title"])}">'
            f'<thead><tr>{labels}</tr></thead><tbody>{values}</tbody></table>')


def prerequisites(n, sections):
    """Locate each optional worked reminder just before the relevant method."""
    source=Path(__file__).resolve().parents[1]/'content'/'math-refreshers.json'
    items=json.loads(source.read_text(encoding='utf-8'))[str(n)]
    out={}
    for item in items:
        key=item['section']
        assert key not in out and sum(s['id']==key for s in sections)==1, (n,key)
        out[key]=(f'<details class="recall recall-near" id="recall-{key}">'
                  f'<summary>Quick refresher · {escape(item["title"])}</summary>'
                  f'<div><p>{escape(item["idea"])}</p>{recall_table(item)}'
                  f'<p>{escape(item["why"])}</p><p><strong>Try it.</strong> {escape(item["ask"])}</p>'
                  '<details><summary>Check the reasoning</summary>'
                  f'<p>{escape(item["answer"])}</p></details></div></details>')
    return out


def review(n, short=False):
    topic, explanation, question, answer = (BASICS if short else METHOD)[n]
    tag='' if short else ' id="refresher"'
    return (f'<details class="recall"{tag}><summary>Quick refresher · {escape(topic)}</summary>'
            f'<div><p>{escape(explanation)}</p><p><strong>Try it.</strong> {escape(question)}</p>'
            f'<details><summary>Check the reasoning</summary><p>{escape(answer)}</p></details>'
            '</div></details>')

