"""Regression checks for the plotted values, with CSV files as independent inputs.

Each number below is a teaching example or a rounded value printed in a
diagram. If the case changes, review the corresponding artwork and text.
No internet access, web driver or notebook packages are required.
"""
from itertools import combinations
from pathlib import Path
import json

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'dist' / 'assets'


def values(actual, expected, decimals):
    np.testing.assert_allclose(actual, expected, atol=0.50001*10**(-decimals), rtol=0)


def raw_checks(stock, stores):
    # One store-week report can be repeated or damaged. Those are separate counts.
    raw = pd.read_csv(ASSETS / 'raw-baseline.csv')
    repairs = pd.read_csv(ASSETS / 'baseline-repairs.csv')
    unique = raw.drop_duplicates().set_index(['store_id', 'week'])
    assert (len(raw), len(unique), len(repairs)) == (1212, 1200, 12)
    assert unique.index.is_unique
    fixed = repairs.set_index(['store_id', 'week'])
    unique.update(fixed)
    truth = stock[stock.week <= 8].set_index(['store_id', 'week'])
    assert set(truth.index) == set(unique.index)
    assert (truth.loc[unique.index, 'stockout_days'] == unique.stockout_days).all()
    # The small illustrated rates and the many-to-many join are distinct cases.
    assert 2 / 10 == 8 / 40 > 3 / 40 and 3 / 40 == .075
    assert len(list((t, p) for t in [1, 2] for p in 'ABC')) == 6
    assert (3+5)/40 == (3+5)*3/120

    assert (4/20, 4/50, 6/30) == (.20, .08, .20)
    assert sum([2, 8, 20])/3 == 10 and sum(x > 10 for x in [2, 8, 20]) == 1
    grid = pd.crosstab(stores.lead_days >= 4, stores.baseline_rate > 10)
    assert grid.to_numpy().tolist() == [[19, 52], [1, 78]]
    values([100*78/79, 100*52/71, 100*78/130], [98.7, 73.2, 60.0], 1)

    # A fixed level and spread give a margin proportional to 1 / sqrt(n).
    values(10 / np.sqrt([25, 50, 100, 400]), [2, 1.41, 1, .5], 2)
    audit = pd.read_csv(ASSETS / 'shelf-audit.csv')
    pair = audit.merge(stock.loc[stock.week == 16, ['store_id','stockout_days']],
                       on='store_id', how='left', validate='one_to_one', suffixes=('', '_system'))
    assert len(pair) == 30 and pair.stockout_days_system.notna().all()
    gaps = (pair.stockout_days-pair.stockout_days_system) * 100 / 140
    counts, _ = np.histogram(gaps, bins=np.arange(-5, 12, 2))
    assert counts.tolist() == [3, 10, 5, 7, 2, 2, 0, 1] and (gaps < 0).sum() == 16
    assert pair.loc[gaps == 5, 'store_id'].tolist() == ['S095']
    assert pair.loc[gaps >= 9, 'store_id'].tolist() == ['S079']
    values(gaps.max(), 9.29, 2)


def slopes(stores):
    assert 10-(6+2*3) == -2
    values(np.log([3/2,5/4]), [.405,.223], 3)
    x, y = stores.lead_days.to_numpy(), stores.baseline_rate.to_numpy()
    xc, yc = x-x.mean(), y-y.mean()
    b = xc@yc / (xc@xc)
    values(b, 1.619, 3)
    values([np.sum((yc-m*xc)**2) for m in (0,1,b,2)], [854.61,454.80,386.39,412.37], 2)
    # Compute HC1 via the influence of each row, independently of fit_ols.
    X = np.column_stack([np.ones(len(x)), x, stores.urban, stores.baseline_demand-100,
                         stores.promotion_share, x*stores.urban])
    inverse = np.linalg.pinv(X)
    residual = y - X @ (inverse @ y)
    U = inverse * residual
    V = U @ U.T * X.shape[0] / (X.shape[0]-X.shape[1])
    var = V[1,1]+V[-1,-1]+2*V[1,-1]
    values([V[1,1], V[-1,-1], 2*V[1,-1], var], [.01471,.02593,-.02965,.01099], 5)
    values(np.sqrt(var), .105, 3)
    # Residualisation uses identical controls on both sides.
    Z = np.delete(X, 1, axis=1)
    xr, yr = (v-Z @ np.linalg.lstsq(Z,v,rcond=None)[0] for v in (x,y))
    values(xr@yr/(xr@xr), (inverse@y)[1], 7)
    values(10+np.outer([1,2],[1.5,1.8]), [[11.5,11.8],[13,13.6]], 1)


def forecast(stock, results):
    assert np.median([92,100,108,130,160]) == 108
    scores = {m['model']:m for m in results['scores']}
    line, curve = scores['Linear regression'], scores['Quadratic']
    for record, target in [(line,[2.790,2.780]), (curve,[2.756,2.800])]:
        assert len(record['fold_rmse']) == 3
        pooled = np.sqrt(np.mean(np.square(record['fold_rmse'])))
        values([record['training_rmse'],pooled], target, 3)
    assert results['selected'] == 'Linear regression'
    train = stock[stock.week.between(3,13)]
    test = stock[stock.week.between(14,16)].copy()
    assert (len(train),len(test)) == (1650,450) and test.exposure.eq(140).all()

    def design(df):
        return np.column_stack([np.ones(len(df)), df[results['features']]])

    fit = np.linalg.lstsq(design(train), train.stockout_rate, rcond=None)[0]
    test['prediction'] = design(test) @ fit
    for key, totals, rmse in [('prediction',[130,352,683],2.963), ('lag_rate',[None,305,None],4.163)]:
        values(np.sqrt(np.mean((test.stockout_rate-test[key])**2)),rmse,3)
        ranking = test.sort_values(['week',key,'store_id'],ascending=[True,False,True])
        for places,total in zip([2,5,10],totals):
            if total is None:
                continue
            picked = ranking.groupby('week').head(places)
            assert len(picked) == places*3 and picked.stockout_days.sum() == total
    values(np.sqrt(np.mean((test.stockout_rate-train.stockout_rate.mean())**2)), 3.880, 3)


def lotteries():
    assert 12+8 == 20 and 14-11 == 3
    y0, y1 = np.array([5,6,7,8]), np.array([4,6,8,7])
    assert (y1-y0).tolist() == [-1,0,1,-1]
    gaps = []
    for pair in combinations(range(4),2):
        offered = np.isin(np.arange(4),pair)
        gaps.append(y1[offered].mean()-y0[~offered].mean())
    assert gaps == [-2.5,-1,-1,.5,.5,2] and np.mean(gaps) == (y1-y0).mean() == -.25


def voluntary(stock, stores, results):
    simulations = results['depth']['simulations']
    values([[row['naive'],row['adjusted']] for row in simulations],
           [[2.99,-.02], [1.13,3.09], [3.01,2.19]], 2)
    assert all(row['total_reduction']==3 for row in simulations)

    rows=stock.loc[stock.cohort.eq('Voluntary') & stock.week.between(17,24)]
    assert len(rows) == 400 and not rows.duplicated(['store_id','week']).any()
    check = rows.loc[rows.store_id=='S051'].sort_values('week')
    assert check.stockout_days.tolist() == [19,20,16,24,15,15,16,17]
    assert (check.stockout_days.sum(), check.exposure.sum()) == (142,1120)
    values(check.stockout_rate.mean(),12.68,2)
    cols = ['lead_days','urban','baseline_rate']
    table=rows.groupby(['store_id','offer'],as_index=False).stockout_rate.mean()
    table=table.merge(stores[['store_id']+cols],on='store_id',validate='one_to_one')
    assert table.shape == (50,6) and table.offer.sum()==26
    waits = table.lead_days >= 4
    gaps = []
    for mask in (waits,~waits):
        rates = table[mask].groupby('offer').stockout_rate.mean()
        gaps.append(rates[0]-rates[1])
    assert pd.crosstab(waits,table.offer).to_numpy().tolist() == [[18,14],[6,12]]
    values(gaps, [3.311,2.063], 3)
    effects = [gaps[0]*w+gaps[1]*(1-w) for w in [12/26,18/50,6/24]]
    values(effects,[2.639,2.512,2.375],3)
    values(effects[-1]*8.4-20,-.05,2)

    assert np.mean([12,12,9])==11 and np.mean([12,9])==10.5
    # Work directly in the logistic model's decision units.
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1.,max_iter=1000))
    model.fit(table[cols],table.offer)
    log_odds = model.decision_function(table[cols])
    caliper = .2*np.std(log_odds,ddof=1)
    offered = np.flatnonzero(table.offer)
    others = np.flatnonzero(table.offer==0)

    def match(same_location):
        pairs=[]
        for i in offered:
            pool = others
            if same_location:
                pool=others[table.urban.iloc[others].to_numpy()==table.urban.iloc[i]]
            delta = np.abs(log_odds[pool]-log_odds[i])
            # Store IDs are sorted in the input. Break numerical ties by ID.
            j = pool[np.flatnonzero(delta <= delta.min()+1e-8)[0]]
            if abs(log_odds[i]-log_odds[j]) <= caliper:
                pairs.append((i,j))
        return np.array(pairs).T

    left,right=match(False)
    assert len(left)==19 and len(match(True)[0])==18
    y = table.stockout_rate.to_numpy()
    values(np.mean(y[right]-y[left]),3.54,2)
    original=table[cols].to_numpy(dtype=float)
    denom=np.sqrt((original[offered].var(axis=0,ddof=1)+original[others].var(axis=0,ddof=1))/2)
    for a,b,expected in [(offered,others,[.88,-.09,.64]),(left,right,[0,-.52,-.24])]:
        values((original[a].mean(axis=0)-original[b].mean(axis=0))/denom,expected,2)


def rollout(stock,results):
    assert 18-(13-10)-11 == 4 and 18-5-11 == 2
    rows=stock[stock.cohort.eq('Rollout') & stock.week.between(17,32)]
    periods=rows.groupby(['offer',rows.week>=25]).stockout_rate.mean()
    before,after = periods[1,False],periods[1,True]
    first,last = periods[0,False],periods[0,True]
    projected=before+last-first
    reduction=projected-after
    values([before,after,first,last,projected,reduction],[13.73,10.39,10.36,11.60,14.97,4.59],2)
    values(reduction,4.585714,6)
    savings = (reduction-np.array([0,1,2])) * (140/100*6) - 20
    values(savings,[18.52,10.12,1.72],2)
    ci=results['effect']
    values((np.array([ci['low'],ci['high']])-2)*8.4-20,[-3.89,7.33],2)


def check():
    stock = pd.read_csv(ASSETS / 'store-weeks.csv')
    stores = pd.read_csv(ASSETS / 'stores.csv')
    assert len(stock)==4800 and len(stores)==150

    def saved(n):
        return json.loads((ASSETS/f'lesson{n}-results.json').read_text(encoding='utf-8'))

    raw_checks(stock, stores)
    slopes(stores)
    forecast(stock, saved(6))
    lotteries()
    voluntary(stock, stores, saved(8))
    rollout(stock, saved(10))
    print('Verified the worked figures against the case files and the stated illustrative inputs.')


if __name__ == '__main__':
    check()

