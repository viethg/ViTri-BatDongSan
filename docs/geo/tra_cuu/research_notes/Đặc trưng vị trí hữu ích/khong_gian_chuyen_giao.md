# Spatial dependence, cross-market transfer, and government land values as features in price prediction

Notes written 2026-12-06. Verification level for each source:
- **[full text]**: numbers read from the paper's own table or text.
- **[abstract]**: only the abstract or index page was read, so there are no numbers or only the headline claim.
- **[snippet]**: only a search-engine summary was available, so the numbers are unverified.

## Q1. Do spatial-dependence methods beat a model that already has coordinates or submarket dummies?

The methods covered here are neighbour-price/"comps" features, kriging or residual smoothing, spatial autoregressive (SAR/SDM) models and Gaussian-process location terms.

### Takeaway
Explicit spatial-dependence terms clearly help a hedonic model that has **no** location controls. Once good location controls are present, the extra gain is small: about +2 to +2.5 percentage points (pp) of PE10 and about −0.5 to −0.7 pp of mean absolute percentage error (MAPE) when added to OLS with submarket dummies. A flexible tree model (XGBoost or random forest) with lat/lon plus distance features beat a spatial Durbin model (SDM) that used neighbour prices. In linear models, a spatial lag of neighbour prices mostly **substitutes for** location dummies or coordinates.

### Cited Findings
- **Bourassa, Cantoni & Hoesli (2007), "Spatial Dependence, Housing Submarkets, and House Price Prediction", J. Real Estate Finance & Economics 35(2):143–160** [full text, working paper version 2007.03]
  - **Data:** 4,880 detached-house sales in Auckland (1996).
  - **Evaluation:** 100 random 80/20 splits; the reported values are medians across the splits.
  - Adding 33 valuer-defined submarket dummies raised in-sample adjusted R² from 0.722 to 0.798.
  - Out-of-sample results (MAPE = average absolute relative error; PE10 = share of predictions within 10% of the sale price):

    | Model | MAPE, no submarkets | MAPE, with submarkets | PE10, no submarkets | PE10, with submarkets |
    |---|---|---|---|---|
    | OLS | 17.8% | 15.0% | 39.8% | 46.8% |
    | OLS adjusted by mean submarket residual | 16.3% | 15.0% | 43.3% | 46.8% |
    | Geostatistical (exponential) | 15.9% | 14.5% | 44.0% | 49.0% |
    | Geostatistical (robust exponential) | 15.8% | 14.3% | 44.2% | 49.3% |
    | CAR | 18.4% | 15.0% | 38.9% | 47.4% |
    | SAR | 18.1% | 14.6% | 39.2% | 48.0% |

  - The share within 20% rose from 68.7% to 77.9% when submarkets were added to OLS.
  - **Conclusion:** submarket dummies in OLS gained more than any geostatistical or lattice method on its own. Kriging added on top of submarkets gave a further +2.2 to +2.5 pp of PE10.
  - CAR and SAR were worse than OLS without submarkets, because the spatial weight matrix could not be used when predicting new sales.
  - The authors attribute OLS's strong showing to carefully drawn submarkets. — [UNIGE archive (open PDF)](https://access.archive-ouverte.unige.ch/access/metadata/02eb05f3-2b51-4249-b83a-fd04a016f17f/download); [RePEc listing](https://econpapers.repec.org/RePEc:kap:jrefec:v:35:y:2007:i:2:p:143-160)
- **Bourassa, Cantoni & Hoesli (2010), "Predicting House Prices with Spatial Dependence: A Comparison of Alternative Methods", J. Real Estate Research 32(2):139–160** [abstract]
  - **Data:** about 13,000 transactions in Louisville, Kentucky.
  - **Methods compared:**
    - OLS
    - a two-stage model using nearest-neighbour residuals
    - geostatistical models
    - trend-surface models
    - submarkets entered as dummies or as separate equations
  - **Conclusion:** a geostatistical model with *disaggregated submarket* variables performs best. This differs from the Auckland result, so the answer depends on the dataset.
  - I did not obtain the numeric table. — [IDEAS/RePEc](https://ideas.repec.org/a/jre/issued/v32n22010p139-160.html)
- **Case, Clapp, Dubin & Rodriguez (2004), "Modeling Spatial and Temporal House Price Patterns: A Comparison of Four Models", JREFE 29(2):167–191** [abstract]
  - **Design:** a competition in which a non-participant held back out-of-sample data to prevent data snooping.
  - **Main finding:** nearest-neighbour transactions matter most for out-of-sample prediction. In the abstract's words, "spatial trend analysis and census tract variables do not perform nearly as well as neighboring residuals."
  - **Improved models produced:**
    - a localised version of Dubin's kriging model
    - a kriging version of Clapp's local regression model
    - a local version of Case's district approach
  - The full text is paywalled, so I have no numbers (not verified). — [IDEAS/RePEc](https://ideas.repec.org/a/kap/jrefec/v29y2004i2p167-191.html); [Springer DOI](https://link.springer.com/article/10.1023/B:REAL.0000035309.60607.53)
- **Deppner & Cajias (2022), "Accounting for Spatial Autocorrelation in Algorithm-Driven Hedonic Models: A Spatial Cross-Validation Approach", JREFE** [full text, open access, Table 4]
  - **Data:** 9,256 Frankfurt asking rents.
  - **Spatial controls:** lat/lon plus OpenStreetMap distances to amenities.
  - **Test set:** a true holdout one quarter ahead.

  | Model | Spatial controls | R² | MAPE | PE10 |
  |---|---|---|---|---|
  | OLS | with | 78.81% | 15.03% | 44.45% |
  | Spatial Durbin (SDM, neighbour lag) | with | 81.62% | 13.77% | 50.54% |
  | Spatial Durbin error model (SDEM) | with | 79.08% | 14.70% | 45.65% |
  | Random forest | with | 85.13% | 12.79% | 52.31% |
  | XGBoost | with | 85.20% | 12.89% | 53.04% |
  | OLS | without | 74.52% | 16.80% | 38.13% |
  | SDM | without | 81.56% | 13.82% | 49.91% |
  | Random forest | without | 80.66% | 15.14% | 44.05% |
  | XGBoost | without | 80.33% | 15.85% | 42.69% |

  - Coordinates plus OSM features add +0.049 R² and −2.96 pp MAPE to XGBoost.
  - They add almost nothing to SDM (+0.0006 R²). The neighbour lag already carries the location information.
  - **Effect of the resampling scheme on XGBoost**, compared with the true holdout:
    - random cross-validation gives R² 90.93% and MAPE 10.53% (over-optimistic)
    - spatial cross-validation gives R² 84.54% and MAPE 13.95% (slightly pessimistic but closer)

  — [Uni Regensburg open PDF](https://epub.uni-regensburg.de/52657/1/Deppner-Cajias2022_Article_AccountingForSpatialAutocorrel.pdf); [Springer](https://link.springer.com/article/10.1007/s11146-022-09915-y)
- **Pace & Hayunga (2020), "Examining the Information Content of Residuals from Hedonic and Spatial Models Using Trees and Forests", JREFE 60(1–2):170–180** [abstract]
  - Bagging gives lower out-of-sample residuals than *global* spatio-temporal methods.
  - Bagging does **not** beat *local* spatio-temporal methods.
  - No numbers obtained. — [IDEAS/RePEc](https://ideas.repec.org/a/kap/jrefec/v60y2020i1d10.1007_s11146-019-09724-w.html); [LSU repository](https://repository.lsu.edu/finance_pubs/59)
- **Yoshida & Seya (2021), "Spatial prediction of apartment rent using regression-based and machine learning-based approaches with a large dataset", arXiv:2107.12539** [abstract]
  - **Data:** Japanese apartment rents, n = 10⁴, 10⁵ and 10⁶.
  - XGBoost had the highest accuracy at every sample size and on every error measure.
  - XGBoost and random forest pull ahead of nearest-neighbour Gaussian-process kriging (NNGP) as n grows.
  - For random forest, "simply adding spatial coordinates to the explanatory variables may be sufficient."
  - No numbers on the abstract page. — [arXiv](https://arxiv.org/abs/2107.12539)
- **Mayer, Bourassa, Hoesli & Scognamiglio (2019), "Estimation and updating methods for hedonic valuation", J. European Real Estate Research** [snippet]
  - Gradient boosting gave the greatest accuracy; the robust method gave the least volatile predictions.
  - Numbers not verified. — [DOI 10.1108/JERER-08-2018-0035](https://www.doi.org/10.1108/JERER-08-2018-0035)

### Inferences
- The pattern is consistent across studies. Most of the location gain comes from the **first** good location control: submarket dummies, coordinates in a tree model, or a neighbour-price lag. A second, overlapping control adds little, on the order of +2 pp PE10 or about −0.5 to −1 pp MAPE in the Auckland and Frankfurt numbers.
- Bourassa 2007 has an "OLS adjusted by mean submarket residual" model. It is structurally close to a target-encoded area price level. Adding it gave about +3.5 pp PE10 on its own, but nothing once submarket dummies were present (46.8% vs 46.8%).
- Lattice models (SAR, CAR, SDEM) are designed for inference. Without a usable weight matrix at prediction time they perform poorly for prediction (Bourassa 2007; Deppner & Cajias 2022).

### Gaps
- I did not obtain the numeric results of Case et al. (2004), Bourassa et al. (2010) or Dubin (1998).
- I found no peer-reviewed study that runs a clean **ablation of k-nearest-neighbour price features on top of lat/lon in gradient boosting** under spatial or held-out-area cross-validation. Das et al. (2020, arXiv:2009.00254) add geo-spatial network embeddings to a baseline that includes location, but the abstract gives no numbers. — [arXiv 2009.00254](https://arxiv.org/abs/2009.00254)
- I found nothing verified on GWR or Gaussian-process location terms added on top of coordinates in a tree model.

## Q2. Does the gain from spatial terms depend on data density (sparse vs dense)?

### Takeaway
The evidence is indirect but consistent:
- **Kriging and Gaussian-process smoothing win at small n.** Flexible models using coordinates catch up, or beat it, at n ≈ 10⁵–10⁶.
- In sparse rural markets, boosting did not beat OLS.
- Spatial surfaces extrapolate badly into areas with no data.
- Unseen areas carry much larger errors.

### Cited Findings
- **Seya & Shiroi (2022), "A Comparison of Residential Apartment Rent Price Predictions Using a Large Data Set: Kriging Versus Deep Neural Network", Geographical Analysis 54(2):239–260** [abstract]
  - Compares NNGP kriging with a deep neural network (DNN) that sees lat/lon, at n = 10⁴, 10⁵ and 10⁶ (Japanese rents).
  - The DNN's accuracy approaches kriging only as n grows, becoming about equal at n ≈ 10⁶. At smaller n, kriging is better.
  - The DNN may do better in the price tails. — [arXiv preprint 1906.11099](https://arxiv.org/pdf/1906.11099); [X-MOL record](https://www.x-mol.com/paper/1369041217872617472)
- **Yoshida & Seya (2021)** [abstract]
  - With XGBoost and random forest in the comparison, tree models overtake NNGP as n grows. XGBoost was best even at n = 10⁴. — [arXiv](https://arxiv.org/abs/2107.12539)
- **Bogin & Shui (2020), "Appraisal Accuracy and Automated Valuation Models in Rural Areas", JREFE 60:40–52** [full text, FHFA WP 18-03 revised 2019]
  - **Data:** Uniform Appraisal Dataset (UAD), Q4 2012–Q1 2016, about 420k rural appraisals. Rural areas have "fewer comparable sales and more heterogeneity."
  - **Out-of-sample results (log price):**

    | Model | R² | RMSE |
    |---|---|---|
    | Hedonic OLS | 0.6803 | 0.3188 |
    | Lasso | 0.6795 | 0.3192 |
    | Random forest | 0.7224 | 0.2971 |
    | Boosting | 0.6755 | 0.3212 |

    Boosting was no better than OLS and took about 24 CPU-hours.
  - **Pooling urban sales into the rural training set** (urban added at 0.5 or 1 per rural sale):
    - random forest: R² 0.8992 / 0.8971, RMSE 0.1790 / 0.1808
    - OLS: 0.6677 / 0.6539
    - boosting: 0.6519 / 0.6436
  - So pooling helped only random forest and slightly hurt the others. The random forest jump is unusually large, and I could not confirm from the text I read how the test set was composed.
  - The authors caution that results may not carry over to dense urban samples. — [FHFA WP 18-03 PDF](https://www.fhfa.gov/document/wp1803.pdf); [IDEAS](https://ideas.repec.org/a/kap/jrefec/v60y2020i1d10.1007_s11146-019-09712-0.html)
- **Pfeifer & Steurer (2024), "Stabilizing Geo-Spatial Surfaces in Data-Sparse Regions – An Application to Residential Property Prices", Univ. Graz WP 2024-11** [abstract]
  - Penalised regression splines for location "overshoot", giving implausible estimates when extrapolating into areas without data (new Vienna apartments, 2020).
  - They propose adding "helper points" in data gaps. — [IDEAS](https://ideas.repec.org/p/grz/wpaper/2024-11.html); [ERES 2022 version](https://ideas.repec.org/p/arz/wpaper/2022_101.html)
- **Kmen, Navratil & Giannopoulos (2026), Transactions in GIS 30(1) e70217** [abstract via TU Wien repository]
  - Vienna new-build apartments, 1-year-ahead predictions in **unseen areas**: MAPE 20–30%.
  - Developing areas: MAPE about 10%. — [TU Wien repositum](https://repositum.tuwien.at/handle/20.500.12708/227052)
- **Deppner & Cajias (2022)** [full text]
  - Random (non-spatial) cross-validation overstates accuracy. For XGBoost, MAPE was 10.53% under random CV, 12.89% on the true holdout and 13.95% under spatial CV.
  - Density effects therefore have to be measured with spatial or held-out-area splits. — [open PDF](https://epub.uni-regensburg.de/52657/1/Deppner-Cajias2022_Article_AccountingForSpatialAutocorrel.pdf)

### Inferences
- Explicit smoothing (kriging, GP, neighbour lags) is most valuable when n per area is small. A tree model with coordinates needs large n to learn the location surface. In sparse or unseen areas, both approaches degrade, and extrapolated surfaces can overshoot.
- Pooling data from another market can reduce variance in sparse areas (Bogin & Shui). The effect depends on the model: there it helped random forest and hurt OLS and boosting.

### Gaps
- I found no study that reports the gain from neighbour-price features **stratified by local sales density** (for example, sales per km² or per street) on top of coordinates.

## Q3. Transfer of a price model to a new city or market with few local sales

### Takeaway
Transfer from data-rich cities clearly helps when the target city has 20–500 sales:
- MetaTransfer cut MAE by about 15–35% against the best no-transfer model.
- Simple fine-tuning recovered most of that gain.
- The benefit shrinks as local data grows.

I found no peer-reviewed rule for "how many local sales are needed", and no direct test of global versus spatially varying recalibration.

### Cited Findings
- **Zhang, Han, Liu, Fan, Wang & Xiong, "Meta-Transfer Learning Powered Temporal Graph Networks for Cross-City Real Estate Appraisal" (MetaTransfer), arXiv:2410.08947, accepted ACM TIST 2026** [full text, HTML v1 table]
  - **Setup:** source cities Chengdu, Wuhan and Guangzhou; target cities Mianyang and Shaoxing, with 20, 100 or 500 target training sales.
  - **Results**, given as MAE (thousands) / MAPE:

    | Target city | Target sales | Best no-transfer baseline | Simple fine-tuning (FT-MTTGN) | MetaTransfer |
    |---|---|---|---|---|
    | Mianyang | 20 | 1.532 / 21.82% | 1.164 / 16.04% | 0.998 / 13.23% |
    | Mianyang | 100 | 1.370 / 19.63% (GBRT) | 1.103 / 15.36% | 0.951 / 12.95% |
    | Mianyang | 500 | 0.984 / 13.04% | 0.911 / 11.53% | 0.837 / 10.63% |
    | Shaoxing | 20 | 3.102 / 22.40% | 2.430 / 17.10% | 2.200 / 16.06% |
    | Shaoxing | 100 | 2.800 / 20.62% | 2.363 / 16.81% | 2.082 / 14.96% |
    | Shaoxing | 500 | 2.524 / 17.29% (GBRT) | 2.208 / 15.08% | 1.993 / 13.82% |

  - The MAE reduction against the no-transfer baseline shrinks with more target data: 34.9% → 14.9% for Mianyang and 29.1% → 21.0% for Shaoxing. — [arXiv HTML v1](https://arxiv.org/html/2410.08947v1); [arXiv abs](https://arxiv.org/abs/2410.08947)
- **Kmen, Navratil & Giannopoulos (2026), "Predicting the Unseen: Transductive Transfer Learning in Real Estate Price Prediction", Transactions in GIS 30(1)** [abstract]
  - The model uses **only spatial features** (118, reducible to about half without loss), chosen because they are temporally stable.
  - **Transfer to unseen Vienna areas:** MAPE 20–30%, with a maximum transfer-induced loss of 11%.
  - **Transfer to another city** with full spatial-feature coverage:
    - maximum negative error below 8%
    - "minimum MAPE 2.08%" for 1-year predictions. This figure looks like a best-case subset and needs the full text before it is used.
  - The number of target-city sales is not given in the abstract. — [TU Wien repositum](https://repositum.tuwien.at/handle/20.500.12708/227052); [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/tgis.70217)
- **Guo et al. (2018), "Homogeneous Feature Transfer and Heterogeneous Location Fine-tuning for Cross-City Property Appraisal Framework", AusDM 2018 / arXiv:1812.05486** [snippet]
  - Transfers the shared-feature part of a network from the source city and fine-tunes the location part on a little target data.
  - Reports "similar or even superior" performance to a fully trained target model.
  - Numbers not verified. — [arXiv](https://arxiv.org/pdf/1812.05486)
- **Bogin & Shui (2020)** [full text]
  - Within one country, borrowing urban sales to train a rural model helped random forest and hurt OLS and boosting (numbers in Q2). This is a form of naive pooling with a market dummy. — [FHFA WP 18-03](https://www.fhfa.gov/document/wp1803.pdf)

### Inferences
- With roughly 20–100 local sales, transfer or pooling plus fine-tuning removes about a quarter to a third of the error in the Chinese-city benchmark. At about 500 sales, the local-only GBRT is already close (13–17% MAPE), and the remaining gain is about 2–3.5 pp MAPE.
- Location effects are the part that does not transfer. That is why the Guo et al. and MetaTransfer designs share structural and attribute effects and re-learn location locally.

### Gaps
- I found no verified study that compares **global** (one intercept or scale) with **spatially varying** recalibration of a transferred AVM.
- I found no verified study that gives a minimum number of local sales for recalibration.
- I found no IAAO or industry standard on cross-market recalibration. I did not reach IAAO documents in this pass.

## Q4. Government land-price tables or assessed values as a predictor

### Takeaway
I found only weak, mostly unverified evidence.
- The one quantified ablation is a Japanese rent study, whose numbers come from a search snippet. Adding official land prices to LightGBM lowered RMSE by about 8%. It is unclear whether its baseline already had fine-grained location.
- I found no verified ablation for US assessed values, Korean official land prices, Chinese benchmark land prices or Vietnamese "bảng giá đất" on top of a model that already had location.

### Cited Findings
- **"Rent Price Prediction Using Machine Learning with Public Land Price, Geospatial, and Demographic Projection Data", ACM conference paper 2025 (DOI 10.1145/3733155.3734911)** [snippet; full text blocked with HTTP 403]
  - **Model:** LightGBM rent prediction in Japan.
  - **RMSE:**

    | Feature set | RMSE |
    |---|---|
    | Basic features | 14,319.50 |
    | + official land price (Model 2, 58 features) | 13,156.83 (−8.1%) |
    | + age-specific population projections (Model 4, 79 features) | 13,072.48 (−8.7%) |

  - The authors read the land price as capturing an area's overall value.
  - Not verified:
    - whether the "basic features" already included coordinates or station distance
    - how the land-price points were joined to listings
  - [ACM DL](https://dl.acm.org/doi/10.1145/3733155.3734911)
- **Kim et al. (2021), "Machine-Learning-Based Prediction of Land Prices in Seoul, South Korea", Sustainability 13(23):13088** [snippet]
  - Random forest and XGBoost on 52,900 Seoul land prices (2017–2020); XGBoost was more accurate.
  - Appraisal-type information was among the inputs, but I could not confirm that it was the official land price (공시지가) or measure its contribution, because MDPI returned HTTP 403. — [IDEAS](https://ideas.repec.org/a/gam/jsusta/v13y2021i23p13088-d688394.html)
- **Taiwan:** Taipei publishes the announced current land value and announced land price as open data by section and land number. This shows the data exists, not that it improves prediction. — [data.gov.tw dataset 122058](https://data.gov.tw/en/datasets/122058)

### Inferences
- An official land-price table is a smoothed, lagged, administrative estimate of location value. It probably **substitutes** for area fixed effects or target-encoded area price levels rather than adding to them. Its marginal value should be largest where local sales are sparse, which is the same logic as Q1 and Q2. This is inferred, not shown by any source I verified.
- Official tables are usually set by area or street and can lag the market. Before relying on one, test it under held-out-area cross-validation and against an area price level computed within each fold.

### Gaps
- No verified quantitative evidence for:
  - US tax-assessed values as an AVM feature beyond location (only industry explainers, which are unsuitable as evidence)
  - Korean official land prices (공시지가) or Chinese benchmark land prices (基准地价) in an ablation
  - any study using Vietnam's provincial land price tables (bảng giá đất) as a machine-learning feature
- Candidate search terms for a follow-up: "공시지가 아파트 가격 예측 머신러닝", "基准地价 房价 预测 特征", "bảng giá đất định giá hàng loạt học máy", and "assessment-to-sales ratio AVM feature".
