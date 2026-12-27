"""Prediction theory, visual explanations, and one chronological worked analysis."""
from functools import lru_cache
import re
import numpy as np
from lesson2_depth import figure,text
from lesson5_depth import graph

CALCULATIONS = '''# Use one validation design for every forecasting procedure.
data = world()['panel'].query('3<=week<=16')
development = data.query('week<=13')
final_test = data.query('week>=14')
features = FORECAST_FEATURES
training = development.query('week<=7')
validation = development.query('8<=week<=9')
first_fit = fit_forecast(training,'Linear regression')
first_predictions = predict_forecast(first_fit,validation)
first_errors = validation.stockout_rate.to_numpy()-first_predictions
result, depth = prediction_analysis()
pooled_mse = sum(300*v*v for v in result['scores'][1]['fold_rmse'])/900
assert np.isclose(np.sqrt(pooled_mse),result['scores'][1]['rmse'])
assert np.isclose(np.sqrt(np.mean(first_errors**2)),result['scores'][1]['fold_rmse'][0])
# Inspect the complete input record before scoring its target week.
frozen = fit_forecast(development,result['selected'],depth['alpha'])
final_predictions = predict_forecast(frozen,final_test)
assert np.isclose(np.sqrt(np.mean((final_test.stockout_rate-final_predictions)**2)),result['rmse'])
clean_basis = forecast_basis(development[features])
assert clean_basis.shape == (1650,18)
assert np.linalg.matrix_rank(np.column_stack([np.ones(1650),clean_basis])) == 19
# A labelled missing-input exercise uses a copy of the first fold.
quality_train = training.copy(); quality_valid = validation.copy()
quality_train.loc[quality_train.store_id.isin(['S001','S002']), 'demand_forecast'] = np.nan
quality_valid.loc[quality_valid.store_id=='S001','demand_forecast'] = np.nan
median = quality_train.demand_forecast.median()
for frame in [quality_train,quality_valid]:
    frame['demand_missing'] = frame.demand_forecast.isna().astype(int)
    frame['demand_filled'] = frame.demand_forecast.fillna(median)
scale_mean = quality_train.demand_filled.mean()
scale_sd = quality_train.demand_filled.std(ddof=0)
quality_valid['demand_z'] = (quality_valid.demand_filled-scale_mean)/scale_sd
assert quality_valid.loc[quality_valid.demand_missing==1,'demand_filled'].eq(median).all()
# The log1p procedure learns its smearing factor on training residuals.
log_fit = fit_forecast(training,'Log-linear')
log_naive = np.expm1(log_fit[0].predict(validation[features]))
log_adjusted = predict_forecast(log_fit,validation)
assert np.allclose(log_adjusted,(log_naive+1)*log_fit[2]-1)
# Build coefficient paths on development data; alpha selection uses validation.
path_alphas = np.logspace(-3,1,25)
path_coefs = np.array([fit_forecast(development,'LASSO',a)[0][-1].coef_ for a in path_alphas])
selected_lasso = fit_forecast(development,'LASSO',depth['alpha'])
lasso_coefficients = selected_lasso[0][-1].coef_
assert np.count_nonzero(abs(lasso_coefficients)>1e-8) == depth['retained']
# One standardized predictor: exact soft-threshold solution.
z = np.array([-1.,-1.,1.,1.]); centered_y = 2*z
soft_coefficients = []
for alpha in [0.,.5,1.,2.,3.]:
    covariance = np.mean(z*centered_y)
    soft_coefficients.append(np.sign(covariance)*max(abs(covariance)-alpha,0))
assert soft_coefficients == [2.,1.5,1.,0.,0.]
# Verify the full Gaussian criteria and the Bernoulli illustration.
for row in depth['criteria']:
    assert np.isclose(row['aic'],row['negative2log']+2*row['parameters'])
    assert np.isclose(row['bic'],row['negative2log']+row['parameters']*np.log(1650))
bernoulli_likelihood = [p**3*(1-p)**2 for p in [.2,.4,.6,.8]]
assert [.2,.4,.6,.8][np.argmax(bernoulli_likelihood)] == .6
'''

DETAIL_TITLES = [
 'Likelihood compares parameter choices using the observed outcomes',
 'Three successes in five trials put the likelihood maximum at 0.6',
 'Gaussian maximum likelihood gives the OLS mean coefficients',
 'Deviance compares the fitted likelihood with a saturated reference',
 'Full information criteria count the variance parameter as well',
 'Expected test error averages over training samples and new outcomes',
 'The absolute-value penalty creates a zero-coefficient region',
 'Pooled RMSE weights squared fold errors by their sample sizes',
 'Smearing estimates an original-scale mean from training residuals',
 'Each validation window fits its own preparation rules',
]
CODE_TITLES = [
 'Construct dated inputs and fit the first validation fold',
 'Pool losses and verify the frozen forecast and clean feature basis',
 'Learn missing-input replacement and scaling from training rows',
 'Retransform log predictions and construct development coefficient paths',
 'Check the selected terms and calculate exact soft-threshold coefficients',
 'Verify the Gaussian criteria and Bernoulli likelihood example',
]

@lru_cache(maxsize=1)
def evidence():
    import retail_case
    ns=dict(retail_case.__dict__)
    exec(compile(CALCULATIONS,'lesson6-shared-calculations','exec'),ns)
    return ns

def loss_picture():
    x=np.linspace(-3,3,121)
    return graph('The loss function determines which misses are expensive',x,np.zeros(len(x)),
      'Error = observed − predicted','Loss (illustrative units)',show_points=False,
      lines=[(x,abs(x),'#276451',False),(x,x*x,'#3259a2',False),(x,np.where(x>0,2*x,-x),'#ad5a20',True)],
      desc='Green: absolute error. Blue: squared error. Orange dashed: twice the cost per point of underprediction. Positive errors mean the forecast was too low.')

def split_picture():
    body=text(30,25,'Ordinary 3-fold validation: exchangeable rows',17)
    for row in range(3):
        for col in range(3):
            x=30+col*218;y=44+row*30
            body+=f'<rect x="{x}" y="{y}" width="208" height="24" rx="4" fill="'+('#e6bd88' if row==col else '#cce0d5')+'"/>'
            body+=text(x+104,y+17,'Validate' if row==col else 'Train',13,'middle')
    body+=text(30,166,'Forecasting: train before each validation window',17)
    for j,(train,valid) in enumerate([('3–7','8–9'),('3–9','10–11'),('3–11','12–13')]):
        y=185+31*j
        body+=f'<rect x="30" y="{y}" width="295" height="25" rx="4" fill="#cce0d5"/>'
        body+=f'<rect x="338" y="{y}" width="180" height="25" rx="4" fill="#e6bd88"/>'
        body+=text(177,y+18,'Train: target weeks '+train,14,'middle')+text(428,y+18,'Validate: '+valid,14,'middle')
    body+='<rect x="540" y="185" width="150" height="87" rx="5" fill="#dfe7f3"/>'
    body+=text(615,215,'Final: weeks',14,'middle')+text(615,241,'14–16',18,'middle')
    body+=text(360,315,'Select → refit weeks 3–13 → final evaluation → later monitoring',14,'middle')
    return figure('Validation must reproduce the information available at prediction time',body,'Top: each independent-observation fold is held out once. Bottom: expanding time windows for this course; the final period is excluded from selection. Boxes indicate roles, not duration.')

def complexity_picture(d):
    scores=d['result']['scores']; choices=[scores[i] for i in [0,1,2]]
    a=np.array([x['training_rmse'] for x in choices]);b=np.array([x['rmse'] for x in choices])
    body=text(45,24,'RMSE (percentage points)',15)
    lo=2.65;hi=3.85;sy=lambda y:260-(y-lo)/(hi-lo)*205
    for tick in [2.7,3.,3.3,3.6,3.8]:
        yy=sy(tick);body+=f'<path d="M65 {yy} H670" stroke="#dce4da"/>'+text(57,yy+4,tick,12,'end')
    for vals,col,dash in [(a,'#276451',''),(b,'#ad5a20',' stroke-dasharray="6 4"')]:
        points=' '.join(f'{110+j*250},{sy(v)}' for j,v in enumerate(vals))
        body+=f'<polyline points="{points}" fill="none" stroke="{col}" stroke-width="3"{dash}/>'
        for j,v in enumerate(vals):body+=f'<circle cx="{110+j*250}" cy="{sy(v)}" r="5" fill="{col}"/>'
    for j,label in enumerate(['Mean: 1','Additive: 6','Quadratic: 19']):body+=text(110+j*250,288,label,14,'middle')
    body+=text(360,320,'Model: mean-equation parameters, including intercept',14,'middle')
    return figure('The quadratic fit improves training loss but worsens validation loss',body,'Green solid: pooled fitting errors across the three training windows. Orange dashed: pooled later-window errors. Both series use original rate units; model labels are categorical, not equally spaced parameter counts.')

def tuning_picture(d):
    rows=d['depth']['tuning'];x=np.log10([v['alpha'] for v in rows]);y=np.array([v['rmse'] for v in rows])
    return graph('Validation selects alpha 0.01 before the final period',x,y,'log₁₀(alpha): −3=.001, −2=.01, −1=.1, 0=1','Validation RMSE (points)',
      lines=[(x,y,'#276451',False)],labels=[(-2,y[1],'Selected')],desc='Each point pools 900 predictions from the same three forward validation windows. Candidate penalties were .001, .01, .1, and 1.')

def paths_picture(d):
    x=np.log10(d['path_alphas']);coeff=d['path_coefs']; names=d['forecast_feature_names']()
    top=np.argsort(abs(d['lasso_coefficients']))[-3:][::-1];cols=['#276451','#3259a2','#ad5a20']
    body='';sx=lambda v:65+(v+3)/4*590;sy=lambda v:250-(v+1.2)/3.4*165
    for v in [-1,0,1]:body+=f'<path d="M65 {sy(v)} H655" stroke="#dce4da"/>'+text(56,sy(v)+4,v,12,'end')
    for j in range(coeff.shape[1]):
        c=cols[list(top).index(j)] if j in top else '#b8c6be';width=3 if j in top else 1
        body+=f'<polyline points="'+ ' '.join(f'{sx(a):.2f},{sy(b):.2f}' for a,b in zip(x,coeff[:,j]))+f'" fill="none" stroke="{c}" stroke-width="{width}"/>'
    chosen=int(np.argmin(abs(x+2)))
    assert abs(x[chosen]+2)<1e-10
    body+=f'<line x1="{sx(-2)}" x2="{sx(-2)}" y1="65" y2="253" stroke="#37544b" stroke-dasharray="4 5" stroke-width="1.6"/>'
    body+=text(sx(-2),54,'Selected α = 0.01',16,'middle')
    terms={'lead_days urban':'Lead × urban','lead_days':'Lead days','promotion_plan':'Promotion planned'}
    for i,j in enumerate(top):
        xx=45+195*i
        body+=f'<path d="M{xx} 18 h25" stroke="{cols[i]}" stroke-width="3"/>'+text(xx+33,24,terms.get(names[j],names[j]),16)
        body+=f'<circle cx="{sx(-2)}" cy="{sy(coeff[chosen,j]):.2f}" r="4" fill="{cols[i]}" stroke="#fffef8" stroke-width="1.5"/>'
    for v in [-3,-2,-1,0,1]:body+=text(sx(v),278,v,12,'middle')
    body+=text(360,311,'log₁₀(α) · coefficients in rate points per standardised feature',13,'middle')
    return figure('A stronger penalty can remove terms from the forecasting equation',body,'Paths fit weeks 3–13. The three largest selected coefficients are highlighted; other paths are gray. Paths illustrate shrinkage, while earlier validation chooses alpha. Correlated-feature paths need not shrink monotonically.')

def coefficients_picture(d):
    terms=d['depth']['terms'][:6];maxv=max(abs(t['coefficient']) for t in terms);body=''
    short={'lead_days urban':'Lead × urban','lead_days':'Lead days','promotion_plan':'Promotion planned','lag_rate urban':'Lag rate × urban','demand_forecast':'Demand forecast','lag_rate lead_days':'Lag rate × lead'}
    for i,t in enumerate(terms):
        y=37+43*i;v=t['coefficient'];length=abs(v)/maxv*190;x=410-length if v<0 else 410
        body+=text(225,y+5,short.get(t['feature'],t['feature']),14,'end')
        body+=f'<rect x="{x:.2f}" y="{y-10}" width="{length:.2f}" height="20" fill="'+('#ad5a20' if v<0 else '#276451')+'"/>'
        body+=text(625,y+5,f'{v:+.3f}',13)
    body+='<path d="M410 15 V280" stroke="#72847a"/>'+text(360,320,'Rate-point contribution per one training-standard-deviation change',13,'middle')
    return figure('Ten of eighteen constructed features remain in the selected LASSO',body,'Six largest absolute coefficients at alpha .01, fitted to development rows. Each constructed feature is standardized separately. These predictive coefficients are not intervention effects.')

def restore(c):
    from retail_ui import section,table,formula,p,step_link
    from curriculum_content import teach,bullets
    from slide_titles import Tree,visual_frames
    d=evidence();r=d['result'];dep=d['depth'];fmt=lambda v:f'{v:.3f}'
    c['sections']=[];c['authored_sections']=True
    c['headlines']={k:v for k,v in c['headlines'].items() if k in {'main','decision-brief','memo','big-picture'}}
    c['brief']='The opening example counted a shop once per day even if three shelves were empty. The chain counts those three missing products separately. Each store now has 140 product-days a week. Can we predict the percentage with stockouts and use five weekly review slots well?'
    c['presentation_points']={'memo':[f"Selected by validation • {r['selected']}",f"Test RMSE • {r['rmse']:.3f} percentage points versus {r['baseline_rmse']:.3f} for the mean forecast",'How would you check the five highest forecasts each week?'],
      'question':['The quadratic model fits past weeks more closely','Validation RMSE • linear 2.780, quadratic 2.800 percentage points','Which model would you refit before opening the test data?'],
      'answer':['The linear model wins by 0.020 percentage points of validation RMSE','Refit it on weeks 3 to 13','Keep the rule fixed while scoring weeks 14 to 16'],
      'truth':['New weekly variation remains after using timely inputs','The generator’s hidden quantities are excluded from model features']}
    c['headlines']['memo']=['Validation favors the additive forecast for this operating task','A better training fit does not justify worse validation performance']
    def block(title,visual,*notes):
        if '<svg' in visual:
            # Preserve the full accessible description; keep the projected caption short.
            captions={
              'The loss function determines which misses are expensive':'Green: absolute. Blue: squared. Orange dashed: asymmetric loss.',
              'Validation must reproduce the information available at prediction time':'Green: training. Orange: validation. Blue: final evaluation. Boxes show roles, not duration.',
              'The quadratic fit improves training loss but worsens validation loss':'Green solid: fitting RMSE. Orange dashed: later-window RMSE. Each label names a candidate model.',
              'Validation selects alpha 0.01 before the final period':'The same 900 held-out rows score each candidate penalty; alpha .01 wins.',
              'A stronger penalty can remove terms from the forecasting equation':'The vertical line marks the selected penalty. The three labelled paths have the largest coefficient magnitudes at that point.',
              'Ten of eighteen constructed features remain in the selected LASSO':'Six largest absolute coefficients; alpha .01; each constructed feature is standardized separately.',
              'Final observed rates versus frozen forecasts':'450 final store-weeks. Above the diagonal: more stockouts than forecast.',
            }
            name=re.search(r'<title>(.*?)</title>',visual).group(1)
            visual=re.sub(r'<figcaption>.*?</figcaption>','<figcaption>'+captions[name]+'</figcaption>',visual,flags=re.S)
            visual=re.sub(r'font-size="(\d+)"',lambda m:m.group(0)+' style="font-size:'+str(max(16,int(m.group(1))+2))+'px"',visual)
        return teach(title,visual,list(notes))
    def put(key,title,body,phase='Worked application'):
        c['sections'].append(dict(**section(key,title,body),phase=phase))
        c['headlines'][key]=[t for t,_ in visual_frames(Tree(body).root,title)]
    put('prediction-task','Define what a useful forecast must predict',
      block('A prediction task specifies the target, decision time, and loss',bullets('At week’s end, choose five stores to review next week','Each store has 140 scheduled product-days','One store has a predicted mean stockout rate of 15%','How many stockout product-days do you expect there?'),
        'Multiply 0.15 by 140 to get 21 expected stockout product-days. Equal exposure makes ranking by expected rate equivalent to ranking by expected count. A regression can supply the rate. A classifier might label the store above target, while a probability forecast estimates the chance of exceeding 10%. Neither tells us how far above the target the rate might be. Each training row pairs inputs X known at the decision date with a store’s later outcome Y. For a live forecast we have only X. Choose the loss, the penalty for a miss, before seeing Y.')+
      block('Squared loss gives large misses more weight than absolute loss',loss_picture(),
        'Suppose the observed rate is 13% and the forecast was 10%. The error is +3 percentage points. Read the graph at +3. Absolute loss is 3, squared loss is 9 and the orange rule charges 6 because the forecast was too low. A forecast of 16% reverses the sign. Only the orange cost changes, falling to 3. Choose the rule before comparing models. For given inputs, the conditional mean minimises expected squared loss and a conditional median minimises expected absolute loss.')+
      block('One large miss changes RMSE more than it changes MAE',table(['Errors (points)','MAE','MSE','RMSE'],[['−1, +1, +4','2.000','6.000','2.449'],['−2, +2, +2','2.000','4.000','2.000']], 'MAE = mean absolute error; RMSE = square root of mean squared error'),
        'Both rows have six percentage points of absolute error over three forecasts. Their mean absolute error (MAE) is 6/3 = 2 points. Now square each miss. The first row gives 1 + 1 + 16 = 18 and the second gives 4 + 4 + 4 = 12. Divide by three to get mean squared errors of 6 and 4 in squared percentage points. Taking square roots gives 2.449 and 2.000 percentage points. We use this root mean squared error (RMSE) to give large misses more weight.')+
      block('Expected prediction error combines bias, variation across fits, and new noise',formula('Expected squared error = bias² + prediction variance + noise variance'),
        'Keep one store profile x fixed and imagine fitting the same procedure to many different training samples. How far is the average forecast from the true mean at x? That signed difference is bias. How much do forecasts vary around their own average? That is fitting variance. Even if every fit gave the true mean, individual weeks would still vary around it. This last source of error is noise. A more flexible fit can reduce bias while increasing variance. One observed miss cannot tell us the three parts.')+
      block('Overfitting learns sample-specific variation that does not improve new predictions',table(['Model behavior','Fitting sample','New outcomes'],[['Too restrictive','Misses persistent structure','Can retain substantial bias'],['More flexible','Can reduce fitting loss','May improve or worsen loss'],['Overfitted','Captures sample-specific variation','Fails to carry that gain forward']], 'Choose useful flexibility by performance outside the fitting rows'),
        'Imagine predicting the same rate for every store. This can underfit by missing persistent differences. At the other extreme, a lookup table can reproduce every past store-week exactly. What value would it return for a week it has never seen? In nested ordinary least squares, adding a term cannot increase the minimum training sum of squares because the old fit is still available with a zero coefficient. If the new term fits noise and worsens later predictions, we have overfitting.'),phase='General theory')
    put('theory-validation','Separate fitting, selection, and evaluation',
      block('Validation must follow the information pattern of the future decision',split_picture(),
        'Suppose we randomly set aside week 8 for one store but let the model train on its week 9 row. The week 9 input for last week’s rate would contain the very outcome we set aside. Ordinary k-fold validation rotates held-out groups and works when rows are interchangeable for the task. Here each fit must use earlier weeks only. Stores recur because we forecast existing stores. To assess new stores, also hold out entire stores.')+
      block('The fitted procedure includes every transformation learned from the data',bullets('Fit on weeks 3 to 7 and forecast weeks 8 and 9','One demand forecast is missing in week 8','Which weeks may supply the replacement median?','When may we calculate a new median?'),
        'Use the median of available demand forecasts from weeks 3 to 7. Keep it for both validation weeks. Even without outcomes, a median that includes week 9 lets future records influence the week 8 forecast. Once week 9 closes, the next fit can use weeks 3 to 9. Save each fit’s scaling values, category rules, coefficients and any correction used to return predictions to rate units. Select the procedure on validation loss, refit on all development weeks and freeze it for the final test. If test results prompt a revision, evaluate that revision on fresh weeks.')+
      block('Pool squared errors before taking the root of a validation score',formula('Pooled RMSE = √[Σ n_f × RMSE_f² / Σ n_f]'),
        'Work backwards from each fold score. Squaring RMSE gives the average squared error. Multiplying by the row count n_f recovers the total squared error for that fold. Add those totals, divide by all validation rows and take one square root. A direct average of RMSEs generally gives a different answer even for equal-sized folds. Choosing a penalty on these scores uses validation information, so we still need a final evaluation.')+
      block('Information criteria trade likelihood fit against parameter count',formula('AIC = −2 log L + 2k; BIC = −2 log L + k log n'),
        'On the same rows and response scale, the likelihood L measures how well the fitted model accounts for the observations. A larger L lowers −2 log L. Each extra identifiable parameter adds 2 to AIC and log n to BIC. Here n=1,650, so the BIC charge is about 7.41. Include residual variance in the Gaussian parameter count k. Prefer the smaller value within each criterion. Later-week RMSE checks how the choice travels beyond the fitting rows.'),phase='General theory')
    put('theory-shrinkage','Control flexibility with a coefficient penalty',
      block('LASSO trades squared fitting loss against the absolute size of coefficients',formula('Minimize RSS/(2n) + α Σ|b_j|; leave the intercept unpenalized'),
        'At α=0, only squared error matters. At positive α, a larger slope in absolute value carries a larger penalty. Changing delivery time from days to hours would divide its unstandardized slope by 24 without changing the forecasts, making that slope cheaper to keep. Standardizing the predictors removes this arbitrary advantage. The corner in the absolute-value penalty lets slopes become exactly zero. Choose α on validation weeks.')+
      block('The penalty creates an exact zero when the fitted signal is small enough',table(['α','Unpenalized slope','LASSO slope'],[[0,2,2],[.5,2,1.5],[1,2,1],[2,2,0],[3,2,0]], 'Illustration: centered y=2z, mean(z²)=1; b=max(2−α,0)'),
        'Here the objective reduces to (b−2)²/2 + α|b| up to a constant. For b above zero its derivative is b−2+α. Setting this to zero gives b=2−α while α is below 2. At α=2 the slope reaches zero. Beyond that point a negative slope would increase both the penalty and the distance from 2 compared with staying at zero. Correlated predictors can produce more complicated paths.')+
      block('Standardization puts each constructed feature on its own training scale',formula('z_j = (x_j − training mean_j) / training SD_j'),
        'For a delivery × promotion interaction, multiply delivery days by the promotion flag first. A store with no promotion contributes a raw product of zero. Now subtract the training mean of that product and divide by its training standard deviation. Multiplying separately standardized inputs would give a different column. A slope is measured in percentage points per training standard deviation of its column. The intercept is the prediction when every standardized column is zero.')+
      block('Feature design and missing-input rules are part of the model',bullets('The promotion flag is either 0 or 1. What does squaring it add?','If the demand forecast is missing, can we still predict?','If the outcome is missing, can we score the forecast?'),
        'Squaring gives 0² = 0 and 1² = 1, so the new column duplicates the flag. For categories, record the reference level and how to handle unseen values. A missing input can be flagged before filling it with a training median. This lets a forecast go ahead. A missing outcome leaves us unable to calculate its error. Record the gap and check which stores it affects before interpreting the score.'),phase='General theory')
    put('theory-scale','Score forecasts on the scale of the decision',
      block('Exponentiating a fitted log value does not recover an arithmetic mean',formula('For log(1+Y): predicted Y = exp(fitted log value) × smearing factor − 1'),
        'Two log errors of −0.2 and +0.2 average to zero. Their multipliers average to (exp(−0.2) + exp(0.2))/2 ≈ 1.0201. For log Y, this turns a naive forecast of 10 into 10.201. The retail model uses log(1+Y) so a zero rate is allowed. Multiply the forecast of 1+Y by the average training multiplier, called the smearing factor, before subtracting 1. A common factor may be inadequate if the error distribution changes across profiles.')+
      block('Compare transformed-target procedures using the same original-scale loss',bullets('One model predicts a rate and another predicts log(1 + rate)','Can we rank them by their training errors?','Return both forecasts to percentage units','Score the same later store-weeks in percentage points'),
        'A smaller log-scale fitting error cannot be compared directly with a rate-scale fitting error. Retransform first and evaluate the forecast that operations would receive. Likewise, a high training R² does not establish a low future prediction loss. The candidate comparison below includes both level and log1p procedures under one chronological validation design.'),phase='General theory')
    row=d['final_test'].iloc[0]
    scaler=d['frozen'][0][0]; estimator=d['frozen'][0][-1]
    raw_slopes=estimator.coef_/scaler.scale_
    raw_intercept=estimator.intercept_-np.sum(estimator.coef_*scaler.mean_/scaler.scale_)
    contributions=[('Intercept',raw_intercept)]+[(name,float(row[name]*coef)) for name,coef in zip(d['features'],raw_slopes)]
    assert np.isclose(sum(value for _,value in contributions),d['final_predictions'][0])
    put('read-data','Place the retail inputs on the decision clock',
      block('Five timely inputs predict the next store-week stockout rate',table(['Input','Available before target week'],[['lag_rate','Previous week’s measured rate'],['lead_days, urban','Store attributes'],['demand_forecast','Target-week planning forecast'],['promotion_plan','Already scheduled promotion']], '150 stores; target weeks 3–16; no alert use in this period'),
        'The outcome is 100 times unavailable product-days divided by 140 scheduled product-days. Each row predicts a target week using the previous week’s rate and plans known beforehand. The realized target-week demand, outcome, and eventual alert status are excluded. This is a weekly forecast for the same stores, not a prediction for a new region.')+
      block('A complete scoring row contains inputs before it contains its outcome',table(['Before week 14: '+row.store_id,'Value'],[['Previous-week rate',f'{row.lag_rate:.3f}%'],['Delivery / urban',f'{int(row.lead_days)} days / {int(row.urban)}'],['Demand forecast',f'{row.demand_forecast:.3f}'],['Promotion planned',int(row.promotion_plan)],['Frozen-model forecast',f'{d["final_predictions"][0]:.3f}%']], 'Model fitted on target weeks 3–13; no week-14 outcome used in this forecast'),
        f'At the end of week 13 the forecast for S001 is {d["final_predictions"][0]:.3f}%. Week 14 then records 18 unavailable product-days out of 140, or 12.857%. The signed error is about −0.175 percentage points. That 12.857% can now serve as the lagged input for week 15. We update what the store has just reported while keeping the fitted coefficients fixed through week 16.')+
      block('The forecast adds an intercept and five input contributions',table(['Original-unit term','Contribution to forecast'],[[name,f'{value:+.5f}'] for name,value in contributions],f'Sum of unrounded contributions = {d["final_predictions"][0]:.5f}% for S001, week 14'),
        'A standardized term b(x−μ)/s contributes (b/s)x and a constant −bμ/s. Divide each slope by its training standard deviation and move all five constants into the intercept. Now multiply by the inputs in their original units. S001 has urban=0, so the urban contribution vanishes. The promotion flag is 1, so the full promotion coefficient enters. Add the unrounded contributions and intercept to recover 13.03171%.'))
    scores=r['scores'][1]['fold_rmse'];first=d['validation'].head(5)
    put('validation-design','Follow one fold from rows to score',
      block('Three expanding windows produce 900 comparable validation predictions',table(['Fold','Training weeks / rows','Validation weeks / rows','Linear RMSE'],[[1,'3–7 / 750','8–9 / 300',fmt(scores[0])],[2,'3–9 / 1,050','10–11 / 300',fmt(scores[1])],[3,'3–11 / 1,350','12–13 / 300',fmt(scores[2])]], 'Each held-out outcome appears once; final weeks 14–16 are excluded'),
        'Read across the first row. Fit the entire procedure on five weeks × 150 stores = 750 rows. Forecast week 8, update the lagged inputs as week 8 closes, then forecast week 9 with the same coefficients. Only then may weeks 8 and 9 join the next training window. Each held-out week is scored once. After selection, refit on all 11 development weeks (1,650 rows) and evaluate on three later weeks (450 rows).')+
      block('Individual squared misses build the first fold’s loss',table(['Store','Week','Observed','Predicted','Squared error'],[[a.store_id,int(a.week),fmt(a.stockout_rate),fmt(d['first_predictions'][i]),fmt(d['first_errors'][i]**2)] for i,a in enumerate(first.itertuples())], 'First five of 300 predictions from the additive model fitted on weeks 3–7'),
        f'For S001 in week 8, observed minus predicted is about 5.714 − 10.869 = −5.155 percentage points. The forecast was high. Squaring the unrounded error gives 26.574 squared percentage points. The five rows illustrate the calculation. Over all 300 rows the squared errors total {np.sum(d["first_errors"]**2):.3f}. Divide by 300 to obtain {np.mean(d["first_errors"]**2):.3f}, then take the square root to get {scores[0]:.3f} percentage points.')+
      block('Pooling the three fold losses gives a 2.780-point validation score',formula(f'√[({scores[0]:.5f}² + {scores[1]:.5f}² + {scores[2]:.5f}²)/3] = {r["scores"][1]["rmse"]:.5f}'),
        'The three validation windows contribute about 2,257.182, 2,527.293 and 2,170.085 squared percentage points. Pooling gives √(6,954.560/900) ≈ 2.780 percentage points. Each window has 300 rows, so averaging the three squared fold scores before taking the root gives the same result. Retain the separate scores too. Weeks 10 and 11 had the largest RMSE.'))
    q=d['quality_valid'].query('store_id=="S001"').iloc[0]
    put('preprocessing','Rehearse a missing forecast before using the procedure',
      block('A training median fills a missing input while an indicator records its absence',table(['Quality exercise','Demand input','Missing flag','Filled value'],[['S001, week 8','Unavailable',1,fmt(q.demand_filled)],['Training rows','10 withheld out of 750','Calculated before fill',f'Median {d["median"]:.3f}']], 'Labelled copy: withhold S001/S002 training forecasts and S001 validation forecasts'),
        'In a practice copy, hide the two stores’ demand forecasts for each of five training weeks. That leaves 750 − 10 = 740 observed training values. Their median is 106.835 demand-index points. When the week 8 forecast for S001 is missing, first set the missing flag to 1, then insert that median. A genuinely observed 106.835 would keep flag 0. The main comparison uses complete data.')+
      block('The validation row uses the training mean and standard deviation unchanged',formula(f'z = ({q.demand_filled:.3f} − {d["scale_mean"]:.3f}) / {d["scale_sd"]:.3f} = {q.demand_z:.3f}'),
        'The numerator measures how far the filled value lies from the training mean. Dividing by the training standard deviation expresses that distance in standard deviations. Both numbers come from the 750 training rows after filling gaps. StandardScaler divides the sum of squared deviations by 750 here. Reuse this scale on validation rows. If you evaluate the missing-input rule as a candidate, include the flag and relearn the median and scale within each training window.'))
    criteria=dep['criteria']
    put('feature-design','Make the flexible model’s complexity explicit',
      block('The quadratic design has eighteen distinct slope features',table(['Feature group','Count'],[['Five original predictors',5],['Squares of three continuous predictors',3],['Pairwise interactions among five predictors',10],['Total slope features',18],['Including intercept: mean-equation rank',19]], 'Exclude urban² and promotion_plan² because each equals its original binary input'),
        'The five inputs give 5 × 4 = 20 ordered pairs of distinct inputs. Each product appears twice because XZ = ZX, leaving ten different products. Add squares for lagged rate, delivery time and demand forecast. Squaring either binary flag would duplicate it. The five original terms, ten products and three squares give 18 slopes. With the intercept all 19 columns are linearly independent in the development data.')+
      block('AIC favors the quadratic fit while BIC favors the additive fit',table(['Mean model','Mean parameters','Total k','AIC','BIC'],[['Additive',6,7,fmt(criteria[0]['aic']),fmt(criteria[0]['bic'])],['Quadratic',19,20,fmt(criteria[1]['aic']),fmt(criteria[1]['bic'])]], 'Full Gaussian criteria on identical 1,650 development rows; k includes residual variance'),
        'Read each column downwards. The quadratic model lowers AIC by 9.827 but raises BIC by 60.484. Its 13 extra parameters cost 26 under AIC and about 96.31 under BIC. The improvement in fit covers only the smaller charge. These Gaussian criteria illustrate the trade-off. Because the same stores recur over time, use chronological validation to evaluate the forecasting decision.'))
    put('calculate','Compare complete forecasting procedures on the same weeks',
      block('The additive regression has the lowest pooled validation RMSE',table(['Procedure','Validation RMSE','Fitting RMSE'],[[x['model'],fmt(x['rmse']),fmt(x['training_rmse'])] for x in r['scores']], 'Same 900 validation rows; fitting losses pool each fold’s own training rows'),
        'The mean-rate rule is the baseline. Additive regression uses the five timely inputs. Quadratic regression uses the clean expansion. Log-linear fits log(1+rate) and applies its training smearing factor. LASSO uses the expansion with alpha selected from .001, .01, .1, and 1. The additive rule wins under the stated criterion; the small differences among the richer candidates do not demonstrate a stable ranking in all future periods.')+
      block('The richer equation improves fitting error without improving later forecasts',complexity_picture(d),
        'From additive to quadratic, fitting RMSE falls from 2.790 to 2.756 points. The extra terms can always reproduce the additive fit by taking zero coefficients. On later weeks, RMSE instead rises from 2.780 to 2.800. Read the two columns separately. Earlier weeks recur in the expanding training sets, while each validation outcome contributes once to the selection score.')+
      block('The log procedure is judged after returning predictions to rate units',table(['First validation fold','Value'],[['Training smearing factor',f'{d["log_fit"][2]:.5f}'],['First naive expm1 forecast',fmt(d['log_naive'][0])],['First adjusted rate forecast',fmt(d['log_adjusted'][0])],['Pooled log-procedure RMSE',fmt(r['scores'][3]['rmse'])],['Pooled level-procedure RMSE',fmt(r['scores'][1]['rmse'])]], 'Adjusted = (naive + 1) × training smearing factor − 1'),
        'Start at 10.446% and undo the subtraction of 1. Multiply 11.446 by 1.02172, then subtract 1 to get about 10.695% using rounded numbers. Full precision gives 10.694%. This correction lets us compare forecasts in percentage points on the same 900 rows. The level model wins by only 2.784 − 2.780 = 0.004 points of RMSE.'))
    put('lasso','Trace the penalty choice into the retained equation',
      block('Rolling validation selects a LASSO penalty of 0.01',tuning_picture(d),
        f'The four candidate penalties produce pooled scores of '+', '.join(f'{x["alpha"]:g}: {x["rmse"]:.4f}' for x in dep['tuning'])+f' points. Alpha {dep["alpha"]:g} minimizes this set. Standardization is refitted inside every fold. The curve reports the selection metric, not the final-period score.')+
      block('Larger penalties shrink the model toward an intercept-only forecast',paths_picture(d),
        'Follow a colored path from left to right as alpha increases. The vertical position is the coefficient of a separately standardized constructed feature. A path reaching zero removes that term at that penalty. All paths here use development rows for illustration. They do not provide an additional reason to change the penalty selected by validation.')+
      block('The selected LASSO retains ten of eighteen candidate features',coefficients_picture(d),
        'The selected LASSO has ten nonzero slopes under a tolerance of 1e−8. The chart shows its six largest absolute coefficients; the appendix’s saved results list all retained terms. Products and main effects should be read as components of one prediction equation. Correlated inputs can exchange signal, so selection is not a claim that these are the unique important variables.'))
    final=d['final_test'];errors=final.stockout_rate.to_numpy()-d['final_predictions'];weekly=[]
    for week in [14,15,16]:
        e=errors[final.week.to_numpy()==week];weekly.append([week,len(e),fmt(np.sqrt(np.mean(e**2))),fmt(np.mean(e))])
    put('interpret','Evaluate the frozen choice on later outcomes',
      block('The final forecast improves on the mean-rate benchmark',table(['Final weeks 14–16','RMSE (points)','MAE (points)'],[['Frozen additive model',fmt(r['rmse']),fmt(r['mae'])],['Development mean forecast',fmt(r['baseline_rmse']),fmt(np.mean(abs(final.stockout_rate-r['baseline'])))]], '450 one-week-ahead predictions; model fitted once on weeks 3–13'),
        'Before opening the test weeks, choose the method with the lowest validation error. The additive model wins on those earlier forecasts. It can now use all the development rows for its final fit, including the rows that helped us choose. This is why we still need weeks 14 to 16 for a fresh test.',
        'The first benchmark predicts 12.57% for every store, the mean from weeks 3 to 13. Across the test weeks the model reduces RMSE by 3.880 − 2.963 = 0.917 percentage points. But the constant benchmark ties all 150 stores. To see whether the model ranks stores well, compare it with a second rule. Give each store its own observed rate from last week.')+
      block('Points above the diagonal reveal weeks when the model underpredicted stockouts',graph('Final observed rates versus frozen forecasts',d['final_predictions'],final.stockout_rate.to_numpy(),'Predicted rate (%)','Observed rate (%)',diagonal=True,desc='Each point is one of 450 final store-weeks. The dashed line is observed=predicted. Observed values are vertical throughout this lesson.'),
        'Read vertical distance from the diagonal as observed minus predicted. Points above it have more stockouts than forecast; points below have fewer. Inspect where misses concentrate across the forecast range and return to the corresponding operating records. Prediction intervals and their targets were developed in Lesson 5; this plot evaluates point predictions.')+
      block('Track both error size and average underprediction across weeks',table(['Target week','Rows','RMSE','Mean error'],weekly,'Mean error = observed − predicted; positive means average underprediction'),
        'Every weekly mean error is negative. In week 16, forecasts exceeded observed rates by 0.849 percentage points on average, while RMSE was 3.030 points. Positive and negative misses can cancel in the mean. Track both numbers each week, check for missing inputs or changed delivery and promotion patterns, and investigate persistent drift. Once alerts change operations, evaluate again under that policy.'))
    put('act','Use forecasts to allocate a finite review capacity',
      block('Rank stores by forecasts made before the operating week starts',table(['Week 16 review order','Forecast (%)'],[[x['store_id'],fmt(x['prediction'])] for x in r['watchlist']], 'Illustration: review the five highest forecasts at the end of week 15'),
        'Freeze the five picks at the end of week 15. When week 16 closes, read the actual stockout counts in list order. S118 had 20, S131 had 23, S038 had 26, S010 had 21 and S039 had 37. That makes 127 stockout product-days out of 5 × 140 = 700, or 18.14%. S039 ranked fifth but had the most shortages of the five. How would a list based on last week’s rate have done with the same five slots?')+
      block('A useful forecast leads to an action whose effect can be tested',bullets('Save the model version, inputs and dated forecast','After the week, record the outcome and review action','Track errors as operations change','How would we learn whether alerts prevent shortages?'),
        'The replay involved no visits. To learn whether visits help, we could assign visits by lottery among eligible stores. Lesson 7 tests a different action. Among stores S001 to S050, a lottery selects 25 for an alert offer regardless of forecast rank. The result tells us about that offer in the pilot group. We would need more evidence to predict the effect of visiting just the five highest-ranked stores.'))
    c['memo']=f"On the final test, the selected model ({r['selected']}) scored {r['rmse']:.3f} percentage points of RMSE against {r['baseline_rmse']:.3f} for a forecast using the historical mean. Across three weeks, five picks a week identified 352 stockout product-days versus 305 for a ranking by last week’s rate. The extra 47 measure how well we located shortages. How many could an intervention prevent?"
    c['question']='The quadratic model lowers training RMSE but raises validation RMSE. Which rule should operations choose under the stated criterion?'
    c['answer']='Choose linear regression. The quadratic model fits training weeks better, but its validation RMSE is higher by 2.800 − 2.780 = 0.020 percentage points. That is a narrow lead for the linear model. Refit it on weeks 3 to 13 and freeze the coefficients. Using weeks 14–16 to choose the winner would leave no independent test.'
    c['code']=CALCULATIONS
    c['extension_code']="""panel = world()['panel'].query('3 <= week <= 13')
scores = []
for keep_lag in [True, False]:
    keys = []
    inputs = [v for v in FORECAST_FEATURES if keep_lag or v != 'lag_rate']
    errors = []
    window_scores = []
    for end in [7, 9, 11]:
        train = panel[panel.week <= end]
        valid = panel[panel.week.between(end+1, end+2)]
        model = LinearRegression().fit(train[inputs], train.stockout_rate)
        keys.extend(zip(valid.store_id, valid.week))
        residuals = valid.stockout_rate - model.predict(valid[inputs])
        errors.extend(residuals)
        window_scores.append(np.sqrt(np.mean(residuals**2)))
    assert len(errors) == len(set(keys)) == 900
    if keep_lag:
        reference = keys
    else:
        assert keys == reference
    score = np.sqrt(np.mean(np.square(errors)))
    scores.append(score)
    print("With prior rate" if keep_lag else "Without prior rate")
    print("Windows 8–9, 10–11, 12–13", np.round(window_scores, 5))
    print("Pooled RMSE (points)", len(errors), "rows", score)
    if keep_lag:
        with_rate = np.array(window_scores)
    else:
        increases = np.array(window_scores) - with_rate
        print("Window increases (points)", increases)
        print("Every increase within tolerance?", np.all(increases <= 0.02))
print("Increase in RMSE (percentage points)", scores[1] - scores[0])"""
    c['extension_check']=('1. Subtract the score with the rate from the score without it. Can one window violate a limit even when the pooled score passes? 2. Write down the last completed week at each forecast date. 3. Decide which outcomes are still unseen. The optional cell runs after the notebook setup and checks that each model scores exactly the same store-weeks.',
        '1. Dropping the rate costs about 2.7892 − 2.7798 = 0.0094 percentage points of RMSE. Drop it under the pooled 0.02 rule and keep it under the pooled 0.005 rule. In the last window alone the increase is about 0.023 points, so keep it if every window must pass 0.02. The smaller increases in the first two windows soften the pooled result. Pool squared errors before taking the root. Agree in advance whether the team needs average accuracy or protection in every window.',
        '2. At the end of week 8, the rate is available even though the coefficients remain fixed. At the end of week 7, using that rate would leak future information. For a two-week forecast, train and validate a rule using only inputs available two weeks ahead, including the version of the demand forecast available then.',
        '3. Freeze the inputs and scoring rule. Reserve unseen weeks and specify in advance which stores will remain without alerts throughout the test. Score both models on those same records. The result applies to that group. Reusing weeks 14 to 16 after consulting their results could flatter the revised choice. Learn any replacements for missing inputs from each training window alone.')
    c['technical']=[
      'At the end of week 7, use the last stockout rate, delivery time, location, demand forecast and planned promotion to predict week 8. Keep the same fitted model for week 9, updating the inputs when week 8 closes. Repeat with training through weeks 9 and 11, scoring weeks 10 to 11 and 12 to 13 respectively. Training always starts at week 3. Reserve weeks 14 to 16 for the final check.',
      'Follow first_errors from the first validation window. Two weeks at 150 stores give 300 errors. Squaring each window’s RMSE recovers its mean squared error. Multiply by 300 to recover the sum, add the three sums, divide by 900 and take one square root. Averaging the three square roots directly gives a different score. Use this same sequence to compare changes to the inputs.',
      'Weeks 14 to 16 give 450 forecasts, but each of the 150 stores appears three times. A persistent delivery problem could affect all three errors at one store. Final RMSE summarises the frozen rule’s performance. Treating all 450 errors as independent could overstate the precision of a comparison, so we give no independent-row confidence interval for the difference. The Gaussian information criteria illustrate a working model. Use later weeks to judge forecasting performance.',
      '1. Last week’s stockout rate is costly to retrieve. The team will drop it if validation RMSE rises by at most 0.02 percentage points. Across the same 900 store-weeks the linear model scores 2.7798 points with the rate and 2.7892 without it. Would you drop the rate? Would a tolerance of 0.005 points change your decision? In weeks 12 and 13 alone the scores are 2.6895 with the rate and 2.7128 without. What if the 0.02 limit must hold in every two-week window?\n2. A model fitted through week 7 predicts weeks 8 and 9 one week at a time. Can it use the observed week 8 rate for week 9? What changes if both forecasts must be issued at the end of week 7?\n3. You have seen results for weeks 14 to 16. Some stores start alerts in week 17. How would you test the revised rule for stores operating without alerts?'
    ]
    detail=[
      (formula('L(θ;y) = probability or density of the observed y at parameter θ'),
       'The observations are fixed while the parameter varies. This is not a posterior probability for the parameter. For independent binary observations, the product of Bernoulli probabilities gives the likelihood; for continuous outcomes use their density. Logistic regression supplies probabilities through a link function and maximizes the corresponding Bernoulli likelihood.'),
      (table(['p','Likelihood p³(1−p)²'],[[v,f'{v**3*(1-v)**2:.5f}'] for v in [.2,.4,.6,.8]],'Observed sequence: 1, 0, 1, 1, 0'),
       'For the displayed sequence, three ones contribute p³ and two zeros contribute (1−p)². At p=0.6 the product is 0.03456. Taking logs turns the product into 3 log p + 2 log(1−p). Set its derivative 3/p−2/(1−p) to zero. Multiplying by p(1−p) gives 3(1−p)=2p, hence p=3/5. The negative second derivative confirms a maximum. Counting all orders multiplies the likelihood by the same ten arrangements for every p, leaving the maximum in place.'),
      (formula('ℓ(b,σ²) = −n log(2π)/2 − n log(σ²)/2 − RSS(b)/(2σ²)'),
       'Assume independent normal errors with common variance. Hold σ² fixed. Only the last term depends on b, and the minus sign makes the smallest residual sum of squares (RSS) the best fit. This gives OLS. Now write v=σ². Setting −n/(2v)+RSS/(2v²)=0 gives v=RSS/n. Maximum likelihood uses n here, whereas classical inference adjusts for fitted coefficients. Substitute the maximizing values to obtain −2ℓ=n[log(2π)+1+log(RSS/n)].'),
      (formula('Deviance = 2[ℓ(saturated model) − ℓ(fitted model)]'),
       'A saturated reference fits each observed outcome as fully as its distribution permits. Deviance is not universally just minus twice the fitted log likelihood; the reference term matters. For Gaussian models with known variance it gives RSS/σ². Estimating a separate unrestricted variance in a saturated normal fit creates a boundary issue, so do not use that construction as a generic shortcut.'),
      (table(['Component','Additive','Quadratic'],[['−2 log likelihood',fmt(criteria[0]['negative2log']),fmt(criteria[1]['negative2log'])],['Mean parameters',6,19],['Variance parameters',1,1],['AIC penalty',14,40],['BIC penalty',fmt(7*np.log(1650)),fmt(20*np.log(1650))]],'Same response, same n=1,650, identifiable columns'),
       'The additive model has five slopes, one intercept and one variance parameter, so k=7. Its AIC is 8054.292 + 2 × 7 = 8068.292. The quadratic has 18 slopes, one intercept and one variance parameter, so k=20. The two binary squares would duplicate existing columns and add no identifiable parameters. For BIC, replace 2 by log(1650) in the penalty. Ordinary column counts need separate justification for penalized models such as LASSO.'),
      (formula('E[(Ynew−f̂D(x))² | x] = [E_D f̂D(x)−f(x)]² + Var_D[f̂D(x)] + σ²(x)'),
       'Let m be the average prediction at x across training samples D and let f(x)=E[Y|x]. Write the new miss as (Ynew−f(x)) + (f(x)−m) + (m−f̂D(x)). The middle term is fixed at x. The first and last have mean zero and are independent given x when the new draw is independent of training. On squaring and averaging, all cross-products vanish. The three squares contribute noise, squared bias and fitting variance respectively.'),
      (formula('For centered y,z with mean(z²)=1: b = sign(c) max(|c|−α,0), c=mean(zy)'),
       'Expand the objective to b²/2−cb+α|b| plus a constant. For b>0 the derivative b−c+α gives b=c−α, valid only when c>α. For b<0 the derivative b−c−α gives b=c+α, valid only when c<−α. Otherwise the left derivative at zero is nonpositive and the right derivative is nonnegative. The minimum lies at the corner, where the subgradient contains zero. With correlated predictors, coordinate descent updates one coefficient at a time using the residuals left by the others.'),
      (formula('Σ errors² = Σ_f n_f RMSE_f²; pooled RMSE = √(Σ errors² / Σ_f n_f)'),
       'Imagine one window with 100 errors of magnitude 1 and another with 300 errors of magnitude 3. Pooling gives √[(100 × 1 + 300 × 9)/400] = √7. Giving both windows equal weight instead gives √5. LassoCV averages fold MSEs, so unequal windows can change the choice. Our chronological windows have equal sizes and each held-out row appears once. Minimising pooled MSE or its square root gives the same ranking.'),
      (formula('S_train = mean[exp(log(1+y_train)−f̂(x_train))]; ŷ = exp(f̂(x))S_train−1'),
       'Fit the log model and estimate S using only the current training fold. A single S is a common-smearing working assumption; conditional residual-distribution changes can require a conditional correction. The comparison therefore scores the actual retransformed predictions against validation outcomes in rate units.'),
      (bullets('Fit training median; add missingness flag before filling','Construct the predefined nonredundant feature basis','Fit training means and scales','Fit coefficients and predict later rows'),
       'For the complete data, the main LASSO pipeline constructs deterministic features, then fits StandardScaler and Lasso anew in each window. The separate quality exercise demonstrates imputation explicitly. The shared executable source contains the full implementation.'),
    ]
    references='<p>References: <a href="https://scikit-learn.org/stable/common_pitfalls.html">preprocessing within validation</a>; <a href="https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Lasso.html">LASSO objective and implementation</a>.</p>'
    c['appendix_extra']='<section id="prediction-details"><h2>Reconstruct the prediction method</h2>'+''.join(block(t,v,n) for t,(v,n) in zip(DETAIL_TITLES,detail))+references+'</section>'
    next(s for s in c['sections'] if s['id']=='calculate')['body']+=step_link(6,'calculation')
    return c
