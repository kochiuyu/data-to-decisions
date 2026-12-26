"""Check the small on-paper traces against the state after the relevant cell.

The input is a fresh kernel namespace built from the student notebook. Read
each displayed figure at its printed precision, including signed point gaps.
"""
import math
import numpy as np


def exact_rows(rows, actual):
    assert len(rows)==len(actual), (rows,actual)
    for shown, values in zip(rows,actual):
        assert len(shown)==len(values)
        for label, value in zip(shown,values):
            if isinstance(value, (str,bool,np.bool_)):
                assert str(value)==label, (label,value)
            else:
                s=label.replace('−','-').removesuffix('%')
                decimals=len(s.split('.')[1]) if '.' in s else 0
                error=abs(float(s)-float(value))
                assert error <= .500001 * 10**-decimals, (label,value)


def check_values(item, env):
    tables=[t['rows'][1:] for t in item['tables']]
    n,i = item['n'],item['step']
    if n==1:
        small,wide=env['small'],env['wide']
        selected=small[['store_id','week','stockout_days','exposure']].values.tolist()
        exact_rows(tables[0],selected)
        exact_rows(tables[1],wide.reset_index().values.tolist())
        assert wide.shape==(2,4)
    elif n==2:
        data=env['stores']
        rates=data[data.lead_days>=4].iloc[:4]
        exact_rows(tables[0],[[r.store_id,r.baseline_rate,r.baseline_rate>10,int(r.baseline_rate>10)]
                             for r in rates.itertuples()])
        by_group=env['visits'].loc[:,[10,12,15]]
        assert list(env['summary']['count'])==[79,71]
        exact_rows([r[1:] for r in tables[1]],by_group.values.tolist())
    elif n==3:
        expected=[[r.store_id,r.stockout_rate_audit,r.stockout_rate_system,
                   r.stockout_rate_audit-r.stockout_rate_system] for r in env['paired'].iloc[:3].itertuples()]
        exact_rows(tables[0],expected)
        x=env['differences']
        assert len(x)==30 and np.isclose(x.iloc[2],13*100/140)
        exact_rows([[r[-1]] for r in tables[1]],[[x.mean()],[x.std(ddof=1)],[env['paired_se']],[env['paired_t']]])
        assert round(float(env['paired_p']),3)==.664
    elif n==4:
        values=[[r.store_id,r.lead_days,r.baseline_rate,env['prediction'][k],env['residual'][k]]
                for k,r in enumerate(env['stores'].iloc[:3].itertuples())]
        exact_rows(tables[0],values)
        assert np.allclose(env['beta'],[6.95803,1.61872],rtol=0,atol=.000005)
    elif n==5:
        values=[]
        for place,u in [('Outside',0),('City',1)]:
            for x in (3,4):
                pred=np.dot([1,x,u,0,.2,x*u],env['beta'])
                values.append([place,x,u,x*u,pred])
        exact_rows(tables[0],values)
        assert np.allclose([env['rural_slope'],env['urban_slope']],[1.531,1.759],rtol=0,atol=.0005)
    elif n==6:
        assert np.allclose([env[k] for k in ('median','scale_mean','scale_sd')],
                           [106.835,107.173,11.244],rtol=0,atol=.0005)
        rows=env['quality_valid'].query('week==8').iloc[:3]
        exact_rows(tables[0],[[r.store_id,'NaN' if math.isnan(r.demand_forecast) else r.demand_forecast,
                            r.demand_missing,r.demand_filled,r.demand_z] for r in rows.itertuples()])
    elif n==7:
        assigned=[k in env['assignments'][0][0] for k in range(4)]
        rows=[[k,v,env['y1'][k],env['y0'][k],env['y1' if v else 'y0'][k]] for k,v in enumerate(assigned)]
        exact_rows(tables[0],rows)
        assert env['assignments'][0][1]==-2.5 and env['assignments'][-1][1]==2.
        assert env['ate']==-.25
    elif n==8:
        yn=lambda test: 'Yes' if test else 'No'
        for j,(edges,x,y,held,answer) in enumerate(env['l8_queries'][3:5],1):
            start={x,y}|set(held)
            parents=env['l8_ancestors'](edges,start)
            adj=env['l8_neighbors'](edges,parents)
            blocked=env['l8_separated'](edges,x,y,held)
            vals=[', '.join(sorted(start)),', '.join(sorted(parents-start)) or 'None',
                  yn('A' in parents),yn(y in adj[x]),', '.join(held) or 'Nothing',yn(not blocked),str(blocked)]
            assert vals==[r[j] for r in tables[0]] and answer==blocked,vals
    elif n==9 and i==1:
        shop=env['l9_post'].query("store_id=='S051'").sort_values('week')
        exact_rows(tables[0],shop[['week','stockout_days','exposure','stockout_rate']].values.tolist())
        pooled=env['l9_post'].groupby(['store_id','offer']).stockout_rate.mean()
        assert int(shop.stockout_days.sum())==142 and int(shop.exposure.sum())==1120
        assert np.isclose(pooled.loc[('S051',0)],100*142/1120)
        exact_rows([[r[1]] for r in tables[1]],[[len(x)] for x in (env['l9_post'],pooled,pooled.reset_index(),env['l9_v'])])
    elif n==9 and i==3:
        tr,ct=env['l9_tr'],env['l9_ct']
        c=int(env['l9_nearest'][0])
        assert c==1 and tr.iloc[0].store_id=='S053' and ct.iloc[c].store_id=='S052'
        x=tr[env['l9_vars']].to_numpy()[:,None,:]
        y=ct[env['l9_vars']].to_numpy()[None,:,:]
        gap=x-y
        z=gap[0,c]/env['l9_scale']
        exact_rows([r[1:] for r in tables[0]],list(zip(gap[0,c],env['l9_scale'],z,z**2)))
        assert [r[1] for r in tables[1]]==[' × '.join(map(str,m.shape)) for m in (x,y,gap,env['l9_dist'])]
        assert list(env['l9_candidate'].store_id[:2])==['S052','S093']
        assert np.allclose(env['l9_candidate'].distance[:2],[3.1796,3.2892],atol=.00005,rtol=0)
    elif n==10:
        labels=[['Rollout' if group else 'Other','After' if after else 'Before',
                 ' '.join(str(k) for k in [const,group,after,both]),v]
                for (const,group,after,both),v in zip(env['l10_cells'],env['l10_predictions'])]
        exact_rows(tables[0],labels)
        assert np.allclose(env['l10_beta'],[10.357,3.375,1.239,-4.586],atol=.0005,rtol=0)
    else:
        raise AssertionError('Unexpected hand calculation')

