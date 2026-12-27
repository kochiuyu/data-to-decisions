"""General concepts taught before the shared worked application.

Each item is one slide and its paragraph notes, shared with the reading view.
Notation is introduced here; case-specific values enter only in the application.
"""
from curriculum_content import teach,bullets
from retail_ui import formula,section,table

TITLES = {
1:'Measurement and data preparation',
2:'Distributions and association',
3:'Sampling, estimation, and hypothesis testing',
4:'Simple regression and functional form',
5:'Multiple regression, interactions, and inference',
6:'Prediction, validation, and regularization',
7:'Causal inference and randomized experiments',
8:'Causal diagrams and adjustment',
9:'Regression adjustment and matching',
10:'Difference-in-differences and panel data',
}

def B(title,points,*notes):
    assert len(points)<=4 and all(len(x.split())<=22 for x in points)
    return title,teach(title,bullets(*points),list(notes))

def F(title,equation,*notes):
    return title,teach(title,formula(equation),list(notes))

# Sections form a continuous explanation: definitions, method, interpretation.
THEORY = {
1:[('theory-foundations','Define what the data represent',[
B('A dataset represents a population through defined observations',[
 'Population • all 150 stores over eight weeks','Observation • one store in one week','Variable • the number of stockout product-days','Frame • the store list from which we draw a sample'],
 'Suppose the director asks how often shelves were empty across 150 stores over eight weeks. The target population includes every store during that period. One row could describe a person, a transaction or an organization over a period. Here it describes one store in one week. Each column tells us something about that observation.',
 'Would eight rows labelled S001 be a mistake? Check the week. Eight different weeks give eight valid observations. Two rows labelled S001 for week 4 make a claim about the same observation. Compare their contents before deciding which to keep.'),
B('A sampling design connects the observed sample to its population',[
 'Draw 30 stores from the list of 150','Give every possible set of 30 the same chance','Which stores never made it onto the list?','Which selected stores failed to reply?'],
 'Imagine auditing 30 of the 150 stores. The list you draw from is the sampling frame. In a simple random sample without replacement, each possible set of 30 has the same chance. If the list is complete, each store has a 30 ÷ 150 = 20% chance of selection. One sample may still contain unusually many busy stores. Other probability designs can give stores unequal but known chances.',
 'Check the frame against the store registry. A store absent from the list has no chance of selection. That is a coverage gap. A store selected for the audit that sends no report is a case of nonresponse. Compare respondents with all selected stores on known features such as location. Update the list for coverage gaps and follow up missing reports for nonresponse.'),
B('Measurement quality begins with a common definition',[
 'Validity • does a noon check capture morning shortages?','Reliability • would two observers agree?','Comparability • do stores check at the same time?','Coverage • which stores are missing?'],
 'Suppose one shop checks the shelf at noon and another counts any shortage during the day. A morning shortage resolved by noon counts only under the second rule. A common operational definition specifies what to count, when to check and which values are allowed. Record the rule, units, categories and missing-value codes in a data dictionary.',
 'Ask six questions. What does the measure mean? Does it capture the intended experience (validity)? Would two observers applying the rule agree (reliability)? Can we compare shops and weeks under the same rule? Who is missing? Could those missing shops differ systematically? Two observers can agree perfectly at noon and still miss every morning shortage.'),
B('Measurement scales determine which arithmetic is meaningful',[
 'Nominal • count stores by district','Ordinal • rank demand as low, medium or high','Interval • measure a change in degrees Celsius','Ratio • compare counts of empty shelves'],
 'A store number is a nominal label. Averaging store numbers tells us nothing about service. Low, medium and high demand are ordinal categories with a known order but unknown gaps. Celsius temperature has an interval scale. A rise from 5°C to 10°C is five degrees, but 10°C is not twice as hot. A count of empty checks has a true zero, so ten empty checks are twice as many as five.'),
B('Cross-sections, time series, and panels organize different comparisons',[
 'Cross-section • compare 150 stores in week 1','Time series • follow S001 for eight weeks','Panel • follow all 150 stores for eight weeks','What disappears if we average each store’s weeks?'],
 'Take all 150 stores in week 1 for a cross-section. Follow S001 through eight weeks for a time series. Keep all stores and weeks together for a panel. Averaging each store’s eight weeks gives a cross-section of 150 store averages. You can still compare stores, but you can no longer see when a particular store ran out.'),
]),('theory-collection','Design collection before preparing the file',[
B('A common collection protocol makes measurements comparable',[
 'A shop sold no milk yesterday. Was the shelf empty?','Compare a sales receipt with a shelf check','Agree on the product, time and scoring rule','Train reviewers and decide which details to withhold'],
 'A day with no milk sales could mean nobody wanted milk or that the shelf was empty. A sales log records purchases. A shelf check measures availability. Decide which you need before choosing a source. An application programming interface (API) can retrieve system records. Web pages show displayed offers, administrative records document procedures, surveys and interviews capture answers, and experiments measure responses to an assigned change. When comparing online and shelf prices, match the product, pack size, time, taxes and promotions.',
 'To measure management quality, ask what happened after the last stockout. Give interviewers examples of what earns each score, such as a documented review versus no follow-up. Train them on the same cases. Explain the study and obtain agreement to participate. Keeping scoring thresholds private reduces the temptation to tailor answers. Keeping sales results from interviewers reduces the risk that a successful store gets a higher score simply because it sells more.'),
B('A collection plan assigns purpose, permissions, cost, and ownership',[
 'Which fields do we need, and how often?','Who may use the records and see store IDs?','What will collection and follow-up cost?','Who documents changes to the source?'],
 'Compare collecting new data with reusing an existing source. New collection gives control over definitions and timing but requires staff time, participant effort, and follow-up. An existing source may be faster while requiring work to establish its purpose, coverage, and permitted uses. Make those choices before collecting: identify the needed fields, obtain the applicable permissions or consent, set access and retention rules, and assign responsibility for exceptions.',
 'Attach a short source record: who collected the data; why; when and where; how observations were selected and measured; and what transformations have occurred. Keep variable definitions, units, category codes, valid ranges, and missing-value codes in the codebook. Together, the source record and codebook let a colleague assess both the history of the file and the meaning of its columns.'),
B('The four Vs translate data scale into processing requirements',[
 'Volume • how many records must we store?','Velocity • can reports wait until Friday?','Variety • how do we link a table to a written log?','Veracity • what could confirm a disputed count?'],
 'Translate each V into a design choice. Volume affects storage and computing capacity. Velocity determines whether processing must happen immediately or can run in batches. Variety determines how tables, text, and nested records are connected. Veracity determines source checks and reconciliation rules. Larger collections are useful when they improve the decision; representativeness still depends on the collection process.',
 'Choose a format to fit that task. CSV and TSV exchange plain tables; Excel supports spreadsheet review; JSON and XML represent nested records; Parquet stores typed columns efficiently for analytical work. Preserve delimiters, encoding, data types, and missing-value conventions when converting formats. The storage format does not define what an observation means.'),
]),('theory-method','Organize, combine, and summarize records',[
B('Tidy data and explicit keys make transformations traceable',[
 'In the long table, one row holds one weekly report','Check that store ID and week together identify that row','Each store has two rows here and eight in the full baseline file','Wide format gives each week its own column for each measure'],
 'A key identifies an observation uniquely. A tidy table keeps one observation per row and one variable per column. Store and week together identify a weekly report. Store alone identifies a store profile. Keep these two kinds of observations in related tables. Before moving weeks from rows to columns, check that each store-week has one value per measure. Otherwise, which value would go in that cell?',
 'An entity identifier should be present and stable as names or operating arrangements change. Prefer an identifier that does not encode changeable information such as a manager or region. A primary key uniquely identifies rows in its own table; a foreign key refers to that key from another table. For example, an organization ID can be unique in a registry and repeated in a transaction table whose own key is a transaction ID.'),
('Resolve names to stable entities before checking duplicate observations',
 teach('Resolve names to stable entities before checking duplicate observations',
 table(['Original name','Standard name','Entity ID'],[
  ['North Quay','North Quay','E001'],
  ['N. Quay','North Quay','E001'],
  ['North Quay branch','North Quay','E001'],
  ['North Quay Outlet','North Quay Outlet','E002'],
 ],'Illustrative identity map: reviewed aliases share a stable ID'),[
 'Entity resolution establishes which records refer to the same real-world entity. This illustrative map treats three reviewed aliases as one branch and the outlet as a different branch. Confirm identity with an authoritative registry, address, or other stable attributes; spelling similarity suggests a candidate match rather than establishing identity. Keep the original name alongside the reviewed mapping.',
 'After assigning the entity ID, define the observation key, such as entity plus week, and check duplicate observations. Two aliases can refer to one entity while still describing two valid weeks. Conversely, two records for the same entity-week may repeat the same observation or contain conflicting values. Resolving identity makes that subsequent check meaningful.'
 ])),
B('Join cardinality determines how many rows a merge can produce',[
 'One-to-one • one weekly report and one repair per flagged key','Many-to-one • eight reports link to one store profile','Many-to-many • two reports × three matches give six rows','Which totals would change if each report appeared three times?'],
 'Two weekly reports from one store each match three profiles if we join on store ID alone. The six rows triple both counts and exposure for that store. Its rate stays the same, so checking only the rate would miss the mistake. Its weight in the chain total can change. Check the key and totals as well. A left join retains unmatched reports with blank profile fields. An inner join drops them, changing which stores contribute. For a manager who changes midyear, use the week to select the assignment in force.'),
F('A pooled rate weights each observation by its exposure',
 'Pooled rate = Σ countᵢ / Σ exposureᵢ = Σ weightᵢ × rateᵢ',
 'Read Σ as “add across stores” and i as the store index. Exposure means opportunities for an event. In the milk example A supplied 10 of the 50 checks and B supplied 40. Their weights are 10 ÷ 50 and 40 ÷ 50. Weighting the rates gives 0.2 × 20% + 0.8 × 7.5% = 10%, the same as pooling all five empty checks across 50 checks.',
 'Why does this work? Multiply each store’s rate (empty checks divided by its own checks) by its share of all checks. Its own check count cancels, leaving empty checks at that store divided by all checks. Add those contributions to get the pooled rate. Equal exposure gives every store equal weight. Always report which stores qualified and how many checks they contributed.'),
]),('theory-practice','Make preparation reproducible',[
B('Cleaning is a documented sequence of decisions',[
 'Keep the original export and inspect its contents','Define the key, valid dates and possible counts','Check duplicates, blanks and conflicting values','Log each repair and compare totals before and after'],
 'Inspect before changing data. Distinguish a genuine zero from missing information, and an identical duplicate from conflicting records with the same key. Check that headers and subtotals have not entered the observation rows, dates fall within the intended period, and quantities use consistent units. Record which rule was used and what it changed so that another analyst can reproduce the dataset.'),
B('Recover, exclude, or impute according to the missing-data problem',[
 'Recovery • find the original count in a trusted ledger','Exclusion • state which store-weeks remain','Imputation • label estimated counts and explain the rule','Would busy stores be more likely to go missing?'],
 'Begin by investigating why the value is missing. A failed export can sometimes be repaired from an original ledger. If recovery is impossible, excluding incomplete observations makes the calculation describe those retained. If busy units are less likely to report, for example, the retained sample can overrepresent quieter operations. Compare missingness across relevant groups before choosing the analytical sample.',
 'A ledger can recover a recorded count. Imputation instead estimates a missing value with a rule or model. Flag such estimates, document the inputs and account for their uncertainty. If you keep a missing week’s 140 checks in the denominator while adding nothing to the numerator, the rate treats that week as if all 140 checks found stock. What evidence would justify that claim?'),
B('Automation is useful when its output can be checked',[
 'Predict the row count before running the code','Compare changed rows and totals with that prediction','Save the code alongside the data dictionary','Who checks unexpected results and approves exceptions?'],
 'Suppose an AI assistant suggests dropping duplicate store IDs. Test that suggestion on two weeks from a single store. One valid week would disappear. Specify the input, the intended output and the facts that must stay true, called invariants. Here every verified store-week must survive once. Save the original file, the transformation and the checks separately. Have the person responsible for the reporting rules review exceptions.'),
])],
2:[('explore','Describe a distribution before comparing groups',[
B('Exploratory analysis asks about centre, spread, shape, and relationships',[
 'Two groups of three stores each average 10%','Group A • 10%, 10%, 10%','Group B • 2%, 8%, 20%','With one visit to investigate high rates, where would you go?'],
 'Visit the store at 20% in group B if the aim is to investigate the highest observed rate. Both groups sum to 30 percentage points across three stores, so the means alone cannot identify it. First check that every rate covers the same products and period, with no missing reports. Then examine the centre, spread and shape of the distribution. A table gives exact rates. A graph can reveal clusters, unusual values and relationships worth investigating. This is exploratory data analysis.'),
B('Empirical and theoretical distributions describe different objects',[
 'Draw one store at random from the 150 observed stores','Random variable • the rate you will draw','Empirical distribution • how often each rate occurs','Expected value • the average over all possible draws'],
 'Before you draw, the selected store’s rate is uncertain. Each store has probability 1 ÷ 150. If three stores share a rate, the probability of drawing that rate is 3 ÷ 150. These probabilities describe the empirical distribution. Multiply each distinct rate by its probability and add to get the expected value, here the mean of all 150 rates. For a future week, a theoretical probability distribution assigns probabilities to possible outcomes under stated assumptions. Those probabilities may differ from the frequencies we observed.'),
F('The mean and variance summarize location and squared spread',
 'x̄ = Σxᵢ / n; s² = Σ(xᵢ − x̄)² / (n − 1)',
 'Try three rates of 8%, 10% and 12%. Their mean is 10%. The deviations in percentage points are −2, 0 and +2. Adding them gives zero, so square them before adding to measure spread. The sample variance is (4 + 0 + 4) ÷ (3 − 1) = 4 squared percentage points. Taking the square root gives a standard deviation of 2 percentage points. Why divide by 2? Once we use the sample mean, the three deviations must sum to zero. Knowing two fixes the third. That leaves two degrees of freedom. For independent draws from the same population, dividing by n − 1 corrects the tendency to underestimate population variance when we centre on the sample mean.'),
B('Quantiles describe the distribution through ordered positions',[
 'Sort three rates • 8%, 10%, 12%','Replace 12% with 30%. What happens to the median?','Q₁ and Q₃ mark the 25th and 75th percentiles','IQR = Q₃ − Q₁ measures the spread of the middle half'],
 'The median, or 50th percentile, stays at 10%. The mean rises from 10% to 16%, and the range widens from 4 to 22 percentage points because the maximum moved while the minimum stayed at 8%. A quantile depends on ordered position. When the position falls between observations, software may interpolate between their values. Use the same convention across groups.'),
]),('theory-method','Choose displays and comparisons deliberately',[
B('Histograms, densities, and boxplots expose different distribution features',[
 'Histogram • how many stores fall in each interval?','Density • where do rates cluster?','Boxplot • how far apart are the middle halves?','Which display could hide two distinct peaks?'],
 'Two groups can share the same median and quartiles even if only one has two peaks. A boxplot can hide that difference. Its whiskers commonly reach the most extreme observations within 1.5 IQR of the box. Inspect points beyond those limits before deciding what they mean. Check several histogram bin widths and boundaries. A smooth density curve has total area one, and the area over an interval estimates its share. Too much smoothing can merge peaks. A violin plot shows the density as width on either side of a central axis.'),
B('Comparable group displays use consistent scales and denominators',[
 'In each group, 20 stores exceed the target','One group has 25 stores and the other has 100','Which group needs more visits if each failing store gets one?','Where is failure more common?'],
 'Both groups need 20 visits. Yet 20 ÷ 25 = 80% of the smaller group misses the target, compared with 20 ÷ 100 = 20% of the larger group. Use counts to plan visits and shares to compare how widespread the problem is. Label both group sizes. Keep the period, stockout definition, bin boundaries and axes the same so a difference in chart design cannot masquerade as a difference in service.'),
F('A conditional mean summarizes the observations sharing a characteristic',
 'E[Y | X = x] = the expected outcome at a specified value of X',
 'Conditioning narrows the population being summarized. For a categorical X, estimate the conditional mean within each category. For a continuous X, bins or a fitted curve can summarize the relationship. A scatterplot preserves individual variation that group averages can hide.'),
F('Correlation standardizes the linear co-movement of two variables',
 'Correlation(X,Y) = Cov(X,Y) / [SD(X) × SD(Y)]',
 'Covariance is positive when above-average values of one variable tend to coincide with above-average values of the other. Correlation divides by their standard deviations, removing the measurement units and producing a value from −1 to 1. Inspect the scatterplot as well: a nonlinear relationship can have little linear correlation.'),
B('Description, prediction, and causal explanation answer different questions',[
 'Description • which stores ran out most often last month?','Prediction • which stores are likely to run out next month?','Causation • would faster delivery prevent shortages?'],
 'Last month’s reports can identify stores with high rates. To check a forecast, compare it with what happens in a later month. To judge faster delivery, ask what would have happened to the same stores under their usual schedule. Busy stores might face both longer waits and greater demand. A comparison that accounts for how stores received their schedules is essential before attributing the gap to delivery speed.'),
])],
3:[('theory-foundations','Distinguish the population from its estimate',[
B('A statistic varies across samples while its target parameter stays fixed',[
 'Parameter • the week-16 mean expected rate across all 150 stores','Estimator • average the 30 audited store rates','Estimate • the result from this audit','Sampling distribution • the pattern of estimates across repeated audits'],
 'Two teams draw separate random samples of 30 stores from the same chain and run fresh checks in week 16. Must they report the same number? They aim at the same population value and use the same averaging rule. But the selected stores can differ, and even at the same store the checks can yield different counts. Imagine plotting one dot for each team’s mean. The spread of those dots is what we want the standard error to measure.'),
F('The standard error measures sampling variation in the estimated mean',
 'SE(x̄) = s / √n, for independent observations',
 'A standard deviation (SD) answers “How different are individual stores?” A standard error (SE) answers “How much would the average move across audits?” For independent draws with common variance σ², adding n observations gives variance nσ². Averaging divides the sum by n, so its variance falls by a factor of n² to σ²/n. Take the square root to get σ/√n. When σ is unknown, estimate it with the sample SD, s.',
 'Four times as many independent observations halve this standard error because √4 = 2. The law of large numbers explains why averages settle near the population mean. The central limit theorem explains why standardized averages from large independent samples with the same distribution and finite variance become approximately normal. Many checks at one store share conditions, so keep those checks together when estimating precision.'),
F('A confidence interval combines an estimate with a margin of error',
 '95% mean interval = x̄ ± t₀.₉₇₅,ₙ₋₁ × SE(x̄)',
 'Start at the sample mean. Move the same distance down and up, using the critical value times the standard error as the margin. The multiplier depends on the confidence level and reference distribution. With independent, identically distributed normal observations the 95% t procedure covers the fixed mean in 95% of repetitions. For other distributions this coverage can be approximate.',
 'Interpret the resulting range against the decision threshold and the size of change that matters. Precision concerns how much the estimate varies, not whether the underlying outcome is large or small.'),
F('A sample proportion has uncertainty determined by successes and sample size',
 'p̂ = successes / n; estimated SE(p̂) = √[p̂(1 − p̂) / n]',
 'Code each store as 1 if its rate exceeds the target and 0 otherwise. The average of these indicators is the proportion above target. For independent observations with a common probability, the estimated standard error is largest near a share of one half. If every store scores 1, the plug-in standard error is zero even in a tiny sample. The Wilson interval avoids declaring perfect precision in that case.'),
]),('theory-method','Test a claim using a specified sampling model',[
B('State the null, alternative, and error costs before testing',[
 'Null • the mean stockout rate is 10%','Alternative • the mean exceeds 10%','Type I error • raise a false alarm at 10%','Type II error • miss a real breach of the limit'],
 'Suppose an investigation costs staff time, while missing a breach leaves shelves empty. Which mistake would cost more? Set the significance level before looking at the data to control the chance of a false alarm under the null model. Power is the chance of detecting a specified breach, say a true rate of 12%. It depends on the size of that breach, variability, sample size and significance level. Use a one-sided test for a prespecified upward breach and a two-sided test if either direction matters.'),
F('A test statistic expresses distance from the null in standard-error units',
 't = (estimate − null value) / estimated standard error',
 'Imagine the benchmark is true. How often would repetition produce a test statistic at least as extreme as the one observed? The p-value is that probability under the null model. The alternative tells you which tail or tails to count. A small value signals tension with the benchmark or the model assumptions. It does not give the probability that the benchmark is true.'),
B('The relationship between observations determines the comparison test',[
 'One sample • compare the audit mean with 10%','Paired • measure each store twice and average its change','Independent groups • compare means from two unrelated samples','If 30 stores each report twice, how many changes are there?'],
 'There are 60 measurements but only 30 changes. Subtract the first rate from the second for each store, then use a one-sample t-test on those 30 differences. The paired analysis keeps the link between readings at the same store. With two independent groups there is no natural pairing. Use the uncertainty from both groups, allowing unequal variances with Welch’s test. The collection design determines which comparison makes sense.'),
]),('theory-practice','Use repetition and decision thresholds to interpret evidence',[
B('Bootstrap resampling approximates the estimator’s sampling distribution',[
 'Put each of the 30 audited store rates on a card','Draw a card, record its rate and return it','After 30 draws, plot one dot for the mean','Repeat. Why might the same store appear twice?'],
 'Returning each card makes it available on the next draw. This is sampling with replacement. A repeated store is a valid draw even though we removed duplicate reports in Lesson 1. Here the observed stores stand in for a population of independent units. The spread of repeated means estimates the standard error, and their quantiles can give a percentile interval. Drawing 15 cards without returning them answers a different question.'),
B('Statistical evidence becomes useful when compared with a meaningful effect',[
 'Imagine a 95% interval from 10.2% to 12.8%','Would you investigate if the limit were 10%?','What if an expensive review required evidence of a rate above 12%?'],
 'The entire illustrative interval clears 10%, which supports investigating a breach. The same interval includes rates on both sides of 12%, so it leaves the more expensive decision unresolved. Report the estimate and interval in the original units and compare them with the threshold chosen in advance. A small p-value can accompany a difference too small to matter. If you searched many comparisons, disclose that search and confirm promising findings with fresh evidence.'),
])],
4:[('theory-foundations','Define a regression and its fitted values',[
F('Simple regression represents the conditional mean with a line',
 'Yᵢ = α + βXᵢ + uᵢ; fitted value Ŷᵢ = a + bXᵢ',
 'Imagine all stores with the same delivery time X. Their stockout rates Y vary. The population line α + βX gives their mean rate if the deviations u average to zero at each X. That is what E[u | X] = 0 says. Here α is the intercept and β the slope. We estimate them with a and b from the observed stores.',
 'One chain average ignores delivery time. Four group averages let each delivery time have its own benchmark. A line makes a specific compromise. It allows different benchmarks but requires the same step from two to three days as from four to five.'),
F('Ordinary least squares minimizes squared prediction misses',
 'Choose a and b to minimize Σ[Yᵢ − (a + bXᵢ)]²',
 'At a fixed delivery time, subtract the fitted rate from the observed rate. This signed vertical gap is the residual. Two misses of +2 and −2 percentage points cancel if we add them, yet each contributes 4 squared percentage points to the loss. Doubling a miss quadruples its cost. Ordinary least squares (OLS) chooses the intercept and slope with the smallest total loss.'),
F('The slope measures outcome units per additional predictor unit',
 'b = Cov(X,Y) / Var(X); a = Ȳ − bX̄',
 'A store above average on both measures contributes a positive product to covariance. A store above average on one and below on the other contributes a negative product. Their balance sets the sign of b. Dividing by the variance of X converts that balance to Y units per X unit. If every X is identical, the denominator is zero and we cannot estimate a unique slope. The intercept gives the fitted value at X = 0.'),
]),('theory-method','Evaluate fit and choose a functional form',[
F('Residuals connect individual prediction misses with model fit',
 'eᵢ = Yᵢ − Ŷᵢ; RMSE = √[Σeᵢ² / n]',
 'A positive residual means the outcome exceeds its fitted value. Residual patterns can reveal systematic features missing from the chosen line. RMSE summarizes the squared misses in the original outcome units. On the estimation sample it describes training fit; performance on new observations requires separate evaluation.'),
F('R-squared describes the share of sample variation explained by OLS',
 'SST = SSR + SSE; R² = 1 − SSE / SST',
 'With an intercept, OLS partitions total squared variation around the sample mean into explained and residual components. SST is total variation, SSR explained variation, and SSE residual variation. R-squared is a relative measure of fit; RMSE reports an absolute error scale. Use both with the residual pattern.'),
B('Log transformations change the meaning of a slope',[
 'Level–level • add 1 to X and fitted Y changes by b units','Log–level • add 1 to X and fitted geometric mean Y changes by about 100b% for small b','Level–log • raise X by 1% and fitted Y changes by about b/100 units','Log–log • raise X by 1% and fitted geometric mean Y changes by about b%'],
 'Read the outcome scale first and the predictor scale second. Use natural logs of positive values. In a log–level model, a one-unit rise in X adds b to fitted log Y. Exponentiating gives a factor of exp(b), so the exact percentage change is 100 × (exp(b) − 1). With b = 0.1 this is about 10.52%. In a log–log model a 1% increase in X gives a factor of 1.01 raised to b. Exponentiating the fitted mean log gives a geometric mean. Estimating an arithmetic mean on the original scale also requires accounting for residual variation. Compare models on a common outcome scale.'),
F('Polynomial terms let the marginal association change with X',
 'Ŷ = a + b₁X + b₂X²; slope at X = b₁ + 2b₂X',
 'Read polynomial terms together through the predicted curve. The coefficient of X alone is not a constant slope once X² is included. Higher-order terms provide additional curvature. Plot the resulting predictions over the observed range and ask whether that flexibility captures a useful pattern.'),
F('Splines and local smoothing describe shape with different forms of flexibility',
 'Linear spline: Ŷ = a + bX + c × max(X − knot, 0)',
 'A linear spline changes the slope at a specified knot while keeping the curve continuous. Local smoothing instead fits relationships using nearby observations, often with distance-based weights. Both approaches help examine shape. Their tuning choices control how much detail the curve follows, so compare their implications on the same scale.'),
])],
5:[('theory-foundations','Define the comparison in a multiple regression',[
F('Multiple regression specifies which other variables are held fixed',
 'Yᵢ = β₀ + β₁X₁ᵢ + … + βₖXₖᵢ + uᵢ',
 'A coefficient describes a change in the fitted outcome when its predictor changes and the other included predictors are held fixed. State that comparison explicitly. Variables in the equation determine what is adjusted for; observations determine the population represented. Use complete input profiles when communicating predictions.'),
F('An omitted factor changes a slope through its outcome effect and sorting',
 'β short − β long = γ omitted × δ sorting',
 'Compare a short regression containing X with a longer regression also containing Z, on the same observations. γ is Z’s coefficient in the longer regression. δ is the slope from regressing Z on X. Their product accounts for the change in the X coefficient. A causal interpretation additionally uses the assignment and adjustment argument.'),
B('Indicator variables compare categories with a named reference',[
 'Choose one reference category','With K categories and an intercept, include K−1 indicators','Interpret each coefficient relative to the reference','Use the same coding rules when making predictions'],
 'An indicator takes value one for a category and zero otherwise. Including all categories and an intercept makes one column redundant. The reference category sets the interpretation of the remaining coefficients; it does not remove that category’s observations from the analysis.'),
F('An interaction lets the slope of one predictor depend on another',
 'Ŷ = b₀ + b₁X + b₂Z + b₃XZ; slope in X = b₁ + b₃Z',
 'With a binary Z, the X slope is b₁ in the reference group and b₁+b₃ in the other group. The group difference at a chosen X is b₂+b₃X. For continuous Z, the X slope changes continuously with Z. Interpret the main and interaction terms together at explicitly chosen values.'),
]),('theory-method','Quantify uncertainty and assess the fitted model',[
F('Coefficient uncertainty measures precision of a specified conditional comparison',
 'Large-sample 95% interval = bⱼ ± 1.96 × SE(bⱼ)',
 'A zero-coefficient test compares bⱼ with zero in standard-error units. Robust standard errors allow the residual variance to differ across independent observations. The interval’s target remains the coefficient in the specified model. Changing predictors or reference values can change its interpretation as well as its estimate.'),
B('An individual prediction includes variation beyond uncertainty in the mean',[
 'Mean-response interval: uncertainty about E[Y | X=x]','Prediction interval: uncertainty about a new outcome at x','A new outcome includes residual variation around the mean','Specify the same input profile for both comparisons'],
 'Estimating an average response and predicting one realization are different tasks. A prediction interval includes both coefficient uncertainty and variation of the new outcome around the conditional mean, so it is wider under the same model. The standard simple-regression formula assumes constant residual variance; the worked table makes that specification explicit.'),
B('Fit statistics and residuals reveal complementary aspects of a model',[
 'R-squared summarizes explained sample variation','Adjusted R-squared accounts for the number of fitted parameters','Actual-versus-fitted plots reveal individual misses','Residual patterns suggest what to investigate next'],
 'Adding predictors cannot reduce ordinary training R-squared in nested OLS models. Adjusted R-squared accounts for the degrees of freedom used in fitting. Inspect residuals and plausible input combinations alongside these summaries, then assess future prediction with data not used to select the model.'),
])],
6:[('prediction-task','Define the prediction task and its loss',[
B('Prediction begins with the output needed at the time of action',[
 'Regression • what stockout rate do we expect next week?','Classification • will this store exceed 10%?','Probability • how likely is it to exceed 10%?','Which forecast would you use to rank stores by expected stockout count?'],
 'At the end of week 13, predict one outcome per store for week 14. Every store has 140 scheduled product-days. A predicted mean rate of 15% therefore implies 21 expected stockout product-days. With equal exposure, ranking by predicted mean rate ranks expected counts too. A yes or no label cannot sort stores within a category. A probability ranks the risk of crossing a limit but says little about how far a store might cross it. Choose the output and the scoring rule to match the decision, using only information available when the list is due.'),
F('The loss function determines which prediction errors matter most',
 'MAE = mean |Y − Ŷ|; MSE = mean (Y − Ŷ)²; RMSE = √MSE',
 'Suppose two weekly rate forecasts miss by 1 and 3 percentage points. The mean absolute error is (1 + 3) ÷ 2 = 2 points. The mean squared error is (1 + 9) ÷ 2 = 5 squared points. Taking the square root gives RMSE ≈ 2.24 percentage points. A second model that misses by 2 points both times ties on MAE but wins on RMSE because it avoids the larger miss. Squared loss favours the conditional mean. Absolute loss favours a conditional median.'),
B('Model complexity trades systematic error against estimation variability',[
 'One forecast gives every store the same rate','Another gives every past store-week its own fitted value','Which one can fit the past exactly?','What would it predict for a week it has never seen?'],
 'A lookup table can reproduce every training outcome and still have no entry for next week. This illustrates overfitting. A single average can underfit by ignoring persistent differences across stores. A useful rule learns patterns that recur. Too little flexibility can create systematic error, or bias. Too much can make the fitted rule sensitive to which weeks it saw, increasing variance. Even a good rule leaves unpredictable variation. Test on later observations to see how these forces combine.'),
]),('theory-method','Validate the whole forecasting procedure',[
B('Training, validation, and test data have distinct roles',[
 'Weeks 3 to 7 • first fit for each candidate','Weeks 8 to 13 • validate in three two-week rounds','Weeks 14 to 16 • evaluate the chosen procedure','What goes wrong if we change the model after seeing week 16?'],
 'Once a week influences a choice, it becomes part of development. If you use week 16 to tune the penalty, its score can flatter the revised rule. Reserve fresh weeks for that rule. Here we forecast later outcomes for familiar stores, so the same store can appear on both sides of a time split. To forecast for entirely new stores, also hold out whole stores during evaluation.'),
B('Cross-validation repeats the comparison using multiple development splits',[
 'Example • fit on weeks 3 to 8 and predict week 9','Then fit on weeks 3 to 9 and predict week 10','Compare candidates on the same stores with the same loss','Which information must be withheld at each forecast date?'],
 'These two illustrative splits stay inside the training period. At the first cutoff, hide week 9 outcomes and actual demand. At the second, those observations are history and week 10 outcomes are hidden. This expanding window keeps the starting week fixed. A rolling window drops older weeks as it advances. Average held-out losses across comparable predictions so a single unusual week has less influence. Random folds can suit independent observations but may put future records into the training set here.'),
B('Preprocessing must be learned inside each training fold',[
 'A store’s demand forecast is missing before week 9','Should we replace it with the average from weeks 3 to 8 or weeks 3 to 10?','When should that average be updated?'],
 'For this example, calculate the replacement value from available training forecasts in weeks 3 to 8. Freeze it while scoring week 9. Using weeks 3 to 10 would let future records shape a past forecast. When the training window expands through week 9, recompute the value for the next fit. Apply the same discipline to scaling, category coding and feature selection. Refit the selected procedure on the permitted development data before final testing and carry its fitted rules into use.'),
F('LASSO adds a penalty that can set some slopes to zero',
 'Minimize mean squared loss / 2 + α × Σ|slope coefficients|',
 'The tuning parameter α controls the strength of shrinkage. Larger penalties generally produce smaller coefficients and can eliminate some predictors. Standardize features within training so that their measurement scales do not determine the penalty. Select α using development-data prediction error, not final test performance.'),
F('Information criteria trade likelihood fit against model complexity',
 'AIC = −2 log likelihood + 2k; BIC = −2 log likelihood + k log n',
 'Here k is the number of fitted parameters and n the sample size. Both criteria reward fit and penalize complexity, with different penalties. Compare them under consistent likelihood definitions on the same outcome and observations. Validation directly scores predictions on held-out data and therefore answers a related but distinct question.'),
]),('theory-practice','Return predictions to the operating scale',[
F('Exponentiating a fitted log mean does not generally recover the outcome mean',
 'Estimated mean on the Y scale = exp(fitted log Y) × mean[exp(residual)]',
 'The displayed smearing correction uses the distribution of log-model residuals to return predictions to the outcome scale. A common correction factor assumes the relevant residual distribution is stable across predictor profiles. State whether the target is a mean, median, or another quantity before comparing errors in the original units.'),
B('Deployment continues the evaluation with new outcomes',[
 'Record inputs, forecasts, model version, and actions','Monitor prediction errors and decision outcomes','Review changes in data definitions and population','Set a schedule and criteria for updating the model'],
 'Validation supports a decision to use a forecasting procedure under specified conditions. Deployment produces new evidence about those conditions and the procedure’s usefulness. Monitor the same loss and relevant operational outcomes, and distinguish deterioration in prediction from changes in how the forecast is acted upon.'),
])],
7:[('theory-foundations','Define the causal quantity before estimating it',[
F('A causal effect compares two potential outcomes for the same unit',
 'τᵢ = Yᵢ(1) − Yᵢ(0); observed Yᵢ = DᵢYᵢ(1) + (1−Dᵢ)Yᵢ(0)',
 'D indicates treatment assignment. Y(1) is the outcome under treatment and Y(0) under the comparison condition. Their difference defines an individual causal effect. Only the assigned outcome is normally observed, leaving the other as a counterfactual. Identification requires a design that supplies a credible comparison.',
 'This theory uses treatment minus control as the effect convention. When a smaller outcome is desirable, an improvement is a negative effect; the retail application reports its negative as a positive reduction.'),
F('ATE, ATT, and ATU average effects over different populations',
 'ATE = E[τ]; ATT = E[τ | D=1]; ATU = E[τ | D=0]',
 'ATE is the average treatment effect for the named population. ATT averages effects among treated units and ATU among untreated units. When effects differ across units, these targets need not coincide. Specify the population before choosing which average answers the decision.'),
F('The population effect combines treated and untreated group effects',
 'ATE = P(D=1) × ATT + P(D=0) × ATU',
 'The law of total expectation expresses the overall average using the two groups’ shares. The identity is about potential outcomes and population weights; it does not by itself identify those outcomes from observed data. It explains why a change in the target population can change the average effect.'),
F('An observed mean difference combines a causal effect with selection',
 'E[Y | D=1] − E[Y | D=0] = ATT + E[Y(0) | D=1] − E[Y(0) | D=0]',
 'The final two terms compare the groups under the same untreated condition. They capture selection into treatment: groups could have differed even without treatment. This decomposition shows exactly what randomization or an observational adjustment strategy must address before the observed difference can be interpreted causally.'),
]),('theory-method','Use random assignment to construct the comparison',[
B('Random assignment makes treatment independent of potential outcomes',[
 'Define eligibility before assignment','Assign treatment using a recorded random procedure','Measure the same outcome over the same follow-up period','Analyze uncertainty at the assignment unit'],
 'Under random assignment, treatment and control groups represent the same potential-outcome distributions in expectation. Their mean difference estimates the average effect for the experimental population. A particular draw may contain chance imbalance, which is handled through sampling uncertainty. Assignment records establish the procedure.'),
B('A well-defined intervention connects assignment with the outcome contrast',[
 'Specify the treatment and comparison versions','Track delivery and participation','Design assignment to handle spillovers between units','Pre-specify primary outcomes and operating guardrails'],
 'Consistency links the observed treatment to its defined potential outcome. No interference means one unit’s treatment does not alter another unit’s outcome. Together with a well-defined treatment, these conditions are often grouped under SUTVA. If interactions occur within groups, consider assigning and analyzing at that group level.'),
F('A treatment-indicator regression reproduces the difference in means',
 'Yᵢ = a + bDᵢ + eᵢ; b = treated mean − control mean',
 'With an intercept and a binary treatment indicator alone, the fitted values are the two group means. The treatment coefficient is their difference. The regression and difference-in-means calculations therefore express the same comparison; use uncertainty appropriate to the assignment unit and design.'),
B('Controlled and natural experiments differ in the source of assignment',[
 'Controlled experiment: the study team assigns treatment','Natural experiment: an external rule or event supplies variation','Both require a credible counterfactual comparison','Document eligibility, timing, and implementation'],
 'The defining issue is how the comparison is created. In a controlled randomized experiment, the assignment procedure is designed directly. A natural experiment uses external variation whose operation must support comparability. Understanding that mechanism determines what causal contrast can be learned.'),
]),('theory-practice','Translate an effect into a decision',[
F('The intervention pays when its expected benefit exceeds its cost',
 'Net benefit = value per unit improvement × improvement − intervention cost',
 'Translate the estimated effect and its interval using the stated business valuation. Dividing intervention cost by value per unit improvement gives a break-even threshold. A zero-effect hypothesis and a break-even decision answer different questions. Keep implementation outcomes and the review horizon alongside the financial calculation.'),
])],
8:[('identification','State the observational identification argument',[
B('Conditional exchangeability compares units with the same relevant starting conditions',[
 '(Y(0), Y(1)) independent of D given X','X contains the common causes needed for adjustment','Both treatment options occur at relevant X values','The intervention and outcome are defined consistently'],
 'Conditional exchangeability says that, after conditioning on X, treated and untreated units have comparable potential-outcome distributions. Positivity supplies observations under both options at the profiles relevant to the target. These are the conditions that give an adjusted comparison its causal interpretation; knowledge of the assignment process guides the choice of X.'),
B('A causal diagram records an argument about how variables are connected',[
 'Nodes represent variables; arrows represent proposed direct causal links','A directed acyclic graph has no directed feedback cycle','Time ordering helps distinguish causes from consequences','Evaluate paths relative to the chosen intervention and outcome'],
 'A DAG makes substantive assumptions visible before selecting controls. It describes proposed causal links rather than merely observed correlations. A path is a sequence of connected nodes; whether it transmits association depends on arrow directions and what is conditioned on. The three basic structures establish the rules.'),
]),('theory-method','Read paths before choosing controls',[
F('Conditioning on a mediator blocks part of a causal pathway',
 'Chain: D → M → Y',
 'M is a mediator on this path: treatment changes M and M changes the outcome. Conditioning on M blocks the pathway through it. For a total-effect question, retain that pathway. A direct-effect question requires a different target and additional identification conditions.'),
F('Conditioning on a common cause blocks a backdoor path',
 'Fork: D ← X → Y',
 'X is a common cause of treatment and outcome. The open path through X creates an association beyond the causal effect of D. Conditioning on X blocks this path and compares units with the same relevant starting condition. This is the basic logic of confounding adjustment.'),
F('Conditioning on a collider can open a previously blocked path',
 'Collider: D → C ← Y',
 'The two arrows meet at C, making C a collider on this path. Without conditioning, the path is blocked. Selecting or adjusting for C, or a descendant of C, can open it. Variable roles are path-specific, so evaluate the complete set of relevant paths rather than labeling a variable universally safe or unsafe.'),
B('Backdoor adjustment blocks noncausal paths and preserves the total-effect pathway',[
 'Find paths entering treatment through an incoming arrow','Block those paths with an appropriate adjustment set','Avoid treatment descendants in the standard backdoor set','Check the implied open and blocked paths'],
 'The backdoor criterion gives a sufficient graphical rule for identifying a total effect. Choose a set that blocks the noncausal treatment–outcome paths while preserving causal pathways. Proxies can carry information about unmeasured causes; their usefulness depends on what the diagram and measurement process justify, rather than on correlation alone.'),
]),('theory-practice','Turn conditional comparisons into a population effect',[
B('Subclassification estimates effects within comparable groups',[
 'Define strata using pre-treatment characteristics','Compare treated and untreated outcomes inside each stratum','Check representation of both options','Combine stratum effects using target-population weights'],
 'Subclassification makes adjustment visible as a sequence of within-group comparisons. Under the identification conditions, each comparison estimates an effect for its stratum. Broad strata may leave relevant differences within groups, motivating more detailed regression or matching in the next lecture.'),
F('Different target populations require different weights on the same conditional effects',
 'ATE = Σₓ τ(x)P(X=x); ATT uses P(X=x | D=1); ATU uses P(X=x | D=0)',
 'The conditional effect τ(x) is held fixed while the weighting distribution changes. All-unit, treated-unit, and untreated-unit averages can differ because their populations have different characteristics. Name the population and confirm that the weights sum to one before calculating the overall effect.'),
B('A graph is useful when people can inspect and defend its assumptions',[
 'Explain the timing and mechanism behind each arrow','Distinguish measured variables, proxies, and latent causes','Name the effect and adjustment set','Use software to check the graph’s implications'],
 'Domain knowledge supplies the causal structure. Software or AI can help draw a graph and check path rules once that structure is specified. Discuss why each link belongs, what has been measured, and which alternative explanations matter to the comparison. This makes the statistical adjustment a transparent argument.'),
])],
9:[('theory-foundations','Define the observational comparison and its target',[
B('A target trial specifies the causal question before choosing an estimator',[
 'Define eligibility and the decision time','Specify treatment and comparison strategies','Fix follow-up, outcome, and target population','Explain how the observed assignment differs from that trial'],
 'An observational analysis can be organized around the experiment we would ideally run. This specification aligns treatment, measurement, and follow-up, and clarifies which records belong in the analysis. It also identifies the assignment differences that the adjustment method must address.'),
B('Endogeneity arises when assignment is related to outcome determinants',[
 'Common causes influence both treatment and outcome','Reverse direction makes treatment respond to outcome pressure','Measurement error can leave relevant differences unresolved','Use the causal model to choose pre-treatment adjustment variables'],
 'Adding predictors is useful only in relation to the stated comparison. Confounding, reverse direction, and measurement error can each connect treatment with the outcome error term. The preceding lecture’s graph provides the adjustment argument; this lecture develops ways to implement it under exchangeability, overlap, and consistency.'),
B('Internal and external validity concern different populations and claims',[
 'Internal validity: identify the effect for the study population','External validity: apply the result to a new target population','State eligibility, exclusions, and missing-data rules','Retain the target when comparing estimation methods'],
 'A well-identified study effect may require adaptation to a different population. Trimming observations or excluding unmatched units can also change the target within the study. Keep the population visible when comparing estimates so that a difference between methods is not confused with a difference between the people or organizations represented.'),
]),('theory-method','Estimate adjusted outcomes or construct comparable matches',[
F('Regression standardization averages paired policy predictions for the target population',
 'Estimated ATE = mean over target units of [m̂(1,Xᵢ) − m̂(0,Xᵢ)]',
 'Fit an outcome model m(D,X), then predict each target observation twice: once under treatment and once under control, keeping X fixed. Average the paired differences. For an ATT target, average over treated units. Interactions allow the predicted treatment effect to vary with the covariates.'),
B('Matching specifies which untreated observations represent each treated unit',[
 'Exact matching requires the same covariate values','Coarsened matching compares units within declared bands','Nearest-neighbor matching uses a specified distance','State replacement, calipers, exclusions, and target population'],
 'A matching rule turns the idea of comparability into a reproducible procedure. A caliper limits the maximum acceptable distance; matching with replacement allows one control to serve several treated units. Report retained units and the resulting target. The distance rule and reuse also matter for uncertainty.'),
F('A propensity score summarizes treatment probability given starting characteristics',
 'e(X) = P(D=1 | X)',
 'Under conditional exchangeability, the true propensity score is a balancing score for the observed covariates. Estimate it from pre-treatment information and use it to construct comparisons. A fitted score must still be evaluated for overlap and balance on the actual covariates; a good treatment-prediction score alone does not establish a good causal comparison.'),
F('Standardized mean differences measure balance on a common scale',
 'SMD = (treated mean − comparison mean) / pooled pre-match SD',
 'Using a fixed pre-match denominator makes before-and-after balance comparable. When controls are reused, weight them according to their contribution to the matched sample. Inspect relevant covariates and local overlap, not only the range of propensity scores. Balance diagnoses the observed comparison that the estimator uses.'),
]),('theory-practice','Interpret estimates for the population actually represented',[
B('Regression and matching should be compared for the same target',[
 'Keep eligibility, outcome, and follow-up aligned','Name the target of each estimate','Report unmatched units and model specifications','Compare sensitivity to reasonable adjustment choices'],
 'Regression can predict for a specified population, while matching often estimates an effect among retained treated units. Before comparing their numbers, align those targets and inspect where each obtains its counterfactual information. Agreement is useful evidence about the specification choices; the identification argument continues to come from the study design.'),
])],
10:[('theory-foundations','Define the two-group, two-period comparison',[
B('Difference-in-differences compares changes across treated and comparison groups',[
 'Two groups: treated and comparison','Two periods: before and after treatment','The same outcome definition in all four cells','Stable identifiers preserve the unit-level history'],
 'A before-and-after change combines the intervention with background changes over time. Difference-in-differences uses a comparison group to estimate that background movement. A panel follows the same units across periods, allowing their changes to be calculated directly; define the eligible units and period averages before fitting the model.'),
F('Subtracting the comparison trend removes the shared background change',
 'DiD = (treated after − treated before) − (comparison after − comparison before)',
 'The formula is a treatment-minus-control contrast in changes. The implied untreated outcome for the treated group is its pre-period mean plus the comparison group’s change. Under the identification conditions, the difference from the observed treated outcome estimates the average effect on the treated group.',
 'This lecture uses the conventional signed outcome effect in theory. The retail application reports its negative as a positive reduction in stockouts.'),
F('Parallel trends identifies the missing untreated change for the treated group',
 'E[ΔY(0) | D=1] = E[ΔY(0) | D=0]',
 'The groups may begin at different levels. Parallel trends requires their average untreated changes over the policy period to be the same. With no anticipation of treatment and a stable comparison, the observed control change then supplies the treated group’s missing no-treatment change. Examine the operating history and contemporaneous events to defend that comparison.'),
]),('theory-method','Express the same contrast through regression and first differences',[
F('The group-by-period interaction equals the two-by-two DiD',
 'Yᵢₜ = a + bDᵢ + cAfterₜ + d(Dᵢ × Afterₜ) + eᵢₜ',
 'The intercept is the comparison mean before treatment. b is the initial group difference, c is the comparison group’s change, and d is the additional treated-group change. With the same observations and weights, d reproduces the four-cell calculation. This connects the interaction model to an identifiable comparison rather than a coefficient label alone.'),
F('First differences remove each unit’s time-invariant level',
 'ΔYᵢ = a + bDᵢ + uᵢ',
 'With two periods, differencing reduces the analysis to one change per unit. The treated-minus-comparison difference in those changes recovers the DiD. Preserve the independent unit in the uncertainty calculation; additional repeated rows do not create additional independent assignments.'),
B('Pre-trends, controls, and subgroups address specific parts of the comparison',[
 'Inspect pre-treatment paths and placebo changes','Use baseline covariates to model differences in trends','Report subgroup counts and uncertainty','State weights according to the target population'],
 'Pre-period evidence helps diagnose whether the proposed comparison is plausible, together with knowledge of the business history. Baseline covariates can allow different changes for units with different starting conditions. Subgroup and weighted analyses answer more specific target questions, so retain their sample sizes and definitions beside the estimate.'),
F('A continuous-treatment interaction measures change per unit of a defined exposure',
 'Yᵢₜ = unit terms + time terms + β × exposureᵢ × Afterₜ + eᵢₜ',
 'Replacing a binary treatment indicator with a pre-defined continuous exposure changes the target to an effect gradient. Specify the exposure unit and the corresponding trend assumption. The shared worked case uses a binary intervention; this generalization shows how the same interaction logic extends when an appropriate dose is observed.'),
]),('theory-practice','Complete the causal and business interpretation',[
B('A DiD result belongs to a named population, period, and trend argument',[
 'State the groups, dates, and outcome','Explain the untreated trend comparison','Report the effect and uncertainty in outcome units','Translate the result using the decision’s cost rule'],
 'The final interpretation should connect the design, estimate, and decision. Identify who was treated, which comparison supplies the missing path, and when the effect applies. Translate the outcome effect into a business consequence only after that statistical target is clear, and state how the next implementation will be reviewed.'),
])],
}

def theory_sections(n):
    sections=[]
    titles={}
    for key,heading,blocks in THEORY[n]:
        sections.append(dict(**section(key,heading,''.join(html for _,html in blocks)),phase='General theory'))
        titles[key]=[title for title,_ in blocks]
    return sections,titles
