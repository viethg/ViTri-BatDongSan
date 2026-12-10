# Image, embedding, network-accessibility and parcel-level micro-location features in house-price models: when do they add out-of-sample accuracy?

Scope note: the numbers below come from pages or PDFs opened during this search (full text was extracted for Law et al. 2019, Lu et al. 2014, Law et al. 2017 and Wong et al. 2026). Anything seen only in a search snippet is marked "(snippet only)". "Spatially random split" means test points are mixed in among training points. "Spatial holdout" means a whole region is held out.

## Q1. Satellite / aerial / street-view image features: gain over a model that already has location

### Takeaway
Image features add roughly +0.02 to +0.04 R² (log price) over a hedonic baseline **without coordinates or neighbour prices** when test points are spatially random. The gain roughly doubles (+0.05 to +0.08) when a whole borough is held out. No source found here tests images against a strong baseline that has lat/lon **plus** neighbour-price or target-encoding features. The one study that compares with spatial interpolation (MOSAIKS) finds interpolation of nearby labels slightly **beats** imagery at short range.

### Cited Findings
- **Law, Paige & Russell (2019, ACM TIST 10(5):54), London.** Land Registry transactions (130,557) grouped to the nearest street, giving 40,470 streets with at least one sale. The target is log price. Baseline attributes are year, size, beds, age, type, gravity accessibility to jobs (60 min), distance to nearest park, and shops within 800 m. **The baseline has no coordinates and no borough fixed effects**, and the variable list contains no lat/lon. The image inputs are one Google Street View image per street plus Bing aerial tiles, fed to CNNs. — [arXiv 1807.07155](https://arxiv.org/abs/1807.07155v2)
  - Spatially random 70/15/15 split, test R² (MLP): attributes only 80.74% (MSE 0.08); + Street View 82.97%; + aerial 84.45%; full model 84.67% (MSE 0.05) (13-layer CNN). **ΔR² ≈ +0.022 (street), +0.037 (aerial), +0.039 (both).** Images alone are weak: Street View only 4.9–9.6%, aerial only 15.2–16.0%. — [arXiv 1807.07155](https://arxiv.org/abs/1807.07155v2)
  - Spatial holdout (whole borough of Southwark): attributes only 68.96%; + Street 72.70%; + aerial 75.86%; full model 76.51%. **ΔR² ≈ +0.075.** The authors say the drop from random to holdout is "cut by two thirds" (about 5% instead of 15%). — [arXiv 1807.07155](https://arxiv.org/abs/1807.07155v2)
  - Using the learned "visual desirability" score as one extra feature, R² as Random / Southwark: linear 72.50 → 76.93 / 62.73 → 67.85; additive (GAM) 80.04 → 83.54 / 66.82 → 72.68; **XGBoost 81.72 → 84.13 (+0.024) / 67.78 → 74.23 (+0.065)**. — [arXiv 1807.07155](https://arxiv.org/abs/1807.07155v2)
  - The aerial view helped more than Street View. The authors read this as buyers valuing a visually desirable neighbourhood more than a desirable street. — [arXiv 1807.07155](https://arxiv.org/abs/1807.07155v2)
- **Bency, Rallapalli, Ganti, Srivatsa & Manjunath (arXiv 1610.04805; WACV 2017), London, Birmingham, Liverpool.** A CNN on satellite imagery replaces the spatial contiguity matrix of a spatial autoregressive (SAR) model. The abstract claims "a marked improvement of 57% on top of the SAR baseline". **The metric behind the 57% was not verified** (abstract only). The SAR baseline uses neighbours' prices through spatial weights, so this is one of the few comparisons against a neighbour-price baseline. — [arXiv 1610.04805](https://arxiv.org/abs/1610.04805)
- **Kucklick & Müller (2020, Symposium on Statistical Challenges in E-Commerce Research; arXiv 2006.11406), Asheville NC.** The tabular data include "size, quality, facilities, technical details, and location". The exact location variables were not listed in the text read. The image input is a 600 m × 600 m satellite tile. Results: linear tabular MAPE 14.21%, NN tabular 12.89%, CNN tabular + image **12.00%** (RMSE 55,944 → 51,814; MAE −7% vs the tabular NN). Image gain over the tabular NN: **−0.89 MAPE points.** The page read did not state whether the split was spatial. — [arXiv 2006.11406](https://ar5iv.labs.arxiv.org/html/2006.11406)
- **Rolf et al. (2021, Nature Communications 12:4392), MOSAIKS.** Random convolutional features from satellite imagery feed a ridge regression. The housing target is the average house price per ~1 km grid cell (Zillow ZTRAX, N = 80,420 cells, US).
  - Random holdout R² = **0.52**.
  - Checkerboard spatial extrapolation at δ = 4°: housing performance falls **35%** (about 0.34 implied; this is my arithmetic).
  - **Spatial interpolation of labels slightly outperforms MOSAIKS for housing at small ranges; the two converge at larger distances.**
  - An end-to-end ResNet-18 was 0.03 R² below MOSAIKS on housing. MOSAIKS + ResNet features added +0.05. — [Nature Comms / PMC8292408](https://pmc.ncbi.nlm.nih.gov/articles/PMC8292408)
- **Chen, Liu, Arribas-Bel & Singleton (2022, Landscape and Urban Planning 226:104486).** Geotagged Flickr (user-generated) images added to a hedonic random forest raised R² from **61.9% to 66.5%** (+0.046). The authors call this "minor value". The baseline determinants and the city were not stated on the abstract page. — [Liverpool repository](https://livrepository.liverpool.ac.uk/id/eprint/3161065)

### Inferences
- Every image gain verified here is measured against a baseline **without raw coordinates or neighbour-price or target-encoding features**, except Bency (SAR, metric unverified). Images therefore partly act as a substitute for location. The MOSAIKS result that interpolating nearby labels beats imagery at short range suggests the increment over a strong neighbour-price baseline would be well below the +0.02 to +0.04 seen in London.
- The gain grows under spatial holdout (Law: +0.04 → +0.075). Image features help most where the model cannot borrow prices from neighbours. A held-out street inside a ward whose other streets are in training is closer to the "random split" case than to a held-out borough.

### Gaps
- Poursaeed, Matera & Belongie (2018, Machine Vision and Applications) and the Kang et al. / Fu et al. street-view studies were not opened. Their numbers and baselines are unverified.
- A Thailand land-valuation arXiv preprint reportedly raised the share of predictions within 20% error from 59.26% to 69.55% by adding satellite and aerial imagery (snippet only). The exact paper is probably arXiv 2307.08650, which was not opened.
- A Stanford CS230 student project reportedly gained about 10% R² with lat/lon in the baseline (snippet only, not peer-reviewed).
- No study found that ablates imagery on top of GBM + lat/lon + neighbour-price features with spatial cross-validation.

## Q2. Pretrained location embeddings (SatCLIP, GeoCLIP, GPS2Vec, CSP, Space2Vec, PDFM): improvement over raw coordinates

### Takeaway
On California housing (1990 census block groups), location-only embeddings far exceed an MLP on raw lon/lat: GeoCLIP R² 0.75 and GPS2Vec 0.71 against 0.05. That comparison is not a fair test of coordinates, however, because an MLP on two raw numbers is a known weak learner. Evidence of benefit under extrapolation (held-out continents) exists only for climate, elevation and population tasks, not prices. Results on housing are unstable across papers.

### Cited Findings
- **Klemmer et al., SatCLIP (arXiv 2311.17179; AAAI 2025).** The downstream model is a simple MLP on the location embedding only (no property attributes), with random splits, 10 runs. Table 2 R² on **California housing**:

  | Method | R² |
  |---|---|
  | Identity (raw lon/lat) | 0.05 ± 0.02 |
  | SatCLIP L=10 | 0.35 ± 0.04 |
  | SatCLIP L=40 | 0.57 ± 0.02 |
  | CSP | −0.00 |
  | **GPS2Vec** | **0.71 ± 0.03** |
  | MOSAIKS | 0.24 |
  | **GeoCLIP** | **0.75 ± 0.01** |

  - Median income: Identity −0.84, SatCLIP L=40 0.47, GeoCLIP 0.50.
  - The paper notes that GeoCLIP is competitive on regional tasks.

  — [SatCLIP arXiv html v3](https://arxiv.org/html/2311.17179v3)
- **SatCLIP held-out continent (zero-shot), R²:**
  - Asia population density: Identity 0.03, SatCLIP L=40 0.45, GeoCLIP 0.38.
  - Africa: almost every method is negative, e.g. elevation SatCLIP L=40 −0.21 and Identity −2.43.
  - No housing or price task was tested in extrapolation. — [SatCLIP arXiv html v3](https://arxiv.org/html/2311.17179v3)
- **RANGE (arXiv 2502.19781, 2025)** reports SatCLIP at 0.400 on California housing, and its own method underperforms there. The authors suspect a time mismatch: 1990 census labels against 2020 Sentinel imagery. — [RANGE arXiv](https://arxiv.org/pdf/2502.19781)
- **Climplicit (arXiv 2504.05089)** also "falls short" on California housing. The authors attribute this to price variation independent of climate. — [Climplicit arXiv](https://arxiv.org/pdf/2504.05089)
- **Population Dynamics Foundation Model (Agarwal et al., Google, arXiv 2411.07207).** Its embeddings beat SatCLIP and GeoCLIP on all downstream tasks except tree-cover extrapolation and elevation super-resolution (R²). **No home-price figure was verified** (snippet only). — [PDFM arXiv](https://arxiv.org/abs/2411.07207)

### Inferences
- The large embedding-vs-Identity gaps reflect the weak MLP-on-coordinates baseline. Tree models on lat/lon, or kNN or target-encoding on neighbours, are the relevant baselines for tabular AVMs, and none of these papers reports them. Gains over a GBM with coordinates and neighbour prices are therefore **unknown, and likely much smaller**.
- The embeddings are trained on global imagery or photos. Their resolution (SatCLIP L=10 to L=40 spherical harmonics, roughly tens to hundreds of km for low L) is coarse compared with street-level price variation inside one city. Within a single city, they are unlikely to separate adjacent streets.

### Gaps
- Space2Vec (Mai et al., ICLR 2020), GPS2Vec (Yin et al. 2019) and CSP original papers: no price-regression numbers found.
- No study found that tests pretrained location embeddings for **within-city** house prices against GBM + coordinates, or under low-data and unseen-area regimes for prices.

## Q3. Network accessibility (network distance, travel time, space syntax) vs Euclidean distance

### Takeaway
Network or travel-time metrics give **small, consistent in-sample fit improvements** over Euclidean distance. The clearest case is London, where the Thames with few bridge crossings separates network from straight-line distance. Space-syntax centrality is a significant, positive priced attribute. No out-of-sample ΔR² or MAPE against Euclidean measures was found.

### Cited Findings
- **Lu, Charlton, Harris & Fotheringham (2014, IJGIS 28:660–681), London, 2,108 properties sold in 2001 (postcode geocoded).** Fixed-bandwidth GWR (geographically weighted regression):
  - R²: OLS 0.708; GWR-Euclidean 0.864; GWR-road-network distance 0.875; GWR-travel time 0.885.
  - AICc: 38205.29 / 37382.97 / 37337.39 / 37293.96. The network and travel-time fits reduce AICc by 45.6 and 89.0 below the Euclidean GWR. The authors call this "significant" (a difference of ≥ 3 units counts).
  - **In-sample only.** The authors warn that comparing R² across the GWRs is unwise because the bandwidths differ. — [Maynooth MURAL PDF](https://mural.maynoothuniversity.ie/7852/1/MC_hedon%202014.pdf)
- The earlier conference version notes that the study area is split by the Thames with limited bridge crossings, so network and Euclidean distances differ noticeably. — [Lu et al. 2011, MURAL](https://mural.maynoothuniversity.ie/5756/1/MC_GWR%20London.pdf)
- **Law, Penn, Karimi & Shen (2017, Proc. 11th Space Syntax Symposium), 23 UK cities, 24,988 (2001) + 17,552 (2011) transactions.**
  - The pooled hedonic R² is 74% in both years.
  - Space-syntax integration at a 20 km radius is significant. Its implicit price rose from 0.15 (2001) to 0.21 (2011).
  - The paper does not report a ΔR² against Euclidean distance to the CBD. — [UCL Discovery PDF](https://discovery.ucl.ac.uk/id/eprint/10042786/1/77.pdf)
- **Xiao, Orford & Webster (2016, Environment and Planning B 43(1):108–129), Cardiff.** Argues that topological (space-syntax) network accessibility captures the access-space trade-off better than conventional measures. **Numbers not verified** (the full text was unreachable). — [RePEc](https://ideas.repec.org/a/sae/envirb/v43y2016i1p108-129.html)
- **Orford et al. (2024, Cardiff):** CBD proximity does not continuously raise prices, while street closeness centrality shows a more general relationship with price (snippet only; PDF returned 403). — [ORCA](https://orca.cardiff.ac.uk/167012/1/S%20Orford%202024%20does%20better%20accessibiltiy%20post%20print.pdf)

### Inferences
- Network measures matter most where barriers (rivers, rail, limited bridges) make network distance diverge from straight-line distance. Elsewhere, Euclidean distance and network distance are highly correlated, and the gain is in AICc terms rather than large prediction gains.
- If a model already has fine-grained location (unit-level target encoding), city-wide accessibility is largely absorbed by it. Local centrality, such as street-segment choice or integration at small radii, is the variant more likely to add information within an area.

### Gaps
- No study found that reports **out-of-sample** ΔR², RMSE or MAPE for network vs Euclidean features in an ML AVM with coordinates. The Xiao 2016 and Orford 2024 coefficient tables were not accessible.

## Q4. Parcel-level micro-location (view, floor, noise, frontage vs alley / soi / lane depth)

### Takeaway
Within-building or within-estate attributes carry large, well-identified premiums **even with estate fixed effects**: full view about +22%, partial view about +11%, and about 0.2–0.3% per floor in Hong Kong. Traffic noise costs about 0.64% per dB in meta-analyses. Variables for alley depth or width are documented as significant in Vietnam (Hanoi, Hue, Hoi An), but no verified percent effect was found. None of these studies report out-of-sample ΔR²; the evidence is hedonic and in-sample.

### Cited Findings
- **Wong, Fan, Mok, Lai, Zhao et al. (2026, Buildings 16:1737), Hong Kong, 352 resale transactions in six high-rise estates, 2015–2024.**
  - The model uses log price per area with **estate fixed effects**, floor level, age and a monthly market index.
  - Partial view is about **+11%** and full view about **+22%** compared with nil view (full-view coefficient 0.201***).
  - Floor coefficient 0.002–0.003 per floor (about **0.2–0.3% per floor**). Pooled R² 0.827.
  - Full-view premiums persist across market regimes, while partial-view premiums are state-dependent.
  - The view is an attribute that varies inside a building, so the estate fixed effect cannot absorb it. — [PolyU IRA PDF](https://ira.lib.polyu.edu.hk/bitstream/10397/118597/1/buildings-16-01737.pdf)
- Wong et al. also cite earlier evidence (secondary citation; originals not opened):
  - Jim & Chen (Hong Kong): broad harbour view **+2.97%**, confined harbour view +2.18%, mountain view −6.7%, street view −3.7%.
  - Oh & Lee: about **6%** premium for landscape visibility.
  - Hui et al.: sea views are not uniformly valued in high-storey units.
  - [PolyU IRA PDF](https://ira.lib.polyu.edu.hk/bitstream/10397/118597/1/buildings-16-01737.pdf)
- **Traffic noise:** the Noise Depreciation/Sensitivity Index is the percent price change per dB. In the NDSI literature, the commonly cited value is **−0.64% per dB**, with an interquartile range of 0.26–0.89% (Bertrand 1997 meta-analysis: 16 estimates from 9 studies). — [Univ. Torino paper](https://iris.unito.it/bitstream/2318/1740031/1/Residential%20prices.pdf)
- **Hanoi, Kato & Nguyen (2010, J. Eastern Asia Soc. Transportation Studies 8:1011–1026).** Hedonic price functions for five zones. **Location relative to the nearest street** (frontage vs alley), number of floors and road ratio "affect the property prices significantly". Coefficients were not seen (abstract only). — [J-STAGE](https://www.jstage.jst.go.jp/article/easts/8/0/8_0_1011/_article/-char/en)
- **Ho Chi Minh City sidewalk width (2020):** +1 m of sidewalk is associated with about **+4%** house price (snippet only). — [UiTM / DOAJ record](https://openaccess.library.uitm.edu.my/Record/doaj-269fc94c9fd247b782620d318c6466e0/Details)
- **Bangkok:** a land-price hedonic model for eastern Bangkok includes distance from the plot to the main road and whether the plot connects to a main road (soi effect). The coefficient was not seen. — [Veridian E-Journal](https://he02.tci-thaijo.org/index.php/Veridian-E-Journal/article/download/133120/150659/695770)

### Inferences
- The micro attributes with the largest verified effects (view, floor, frontage vs alley) vary **within** a street, estate or ward, so area-level location encodings structurally cannot capture them. These are the most plausible sources of information beyond "unit" target encoding. In listing data they are often only available from listing text (e.g., "mặt tiền" for street frontage, "kiệt" for alley, "view sông/biển" for river or sea view), not from geometry.
- Effect sizes come from in-sample hedonic coefficients on small samples (e.g., n = 352). They show the attribute is priced, not that adding it reduces out-of-sample MdAPE by a given amount.

### Gaps
- No peer-reviewed percent effect was verified for alley depth or width (hẻm/kiệt/ngõ, soi, Chinese lanes), corner lots, or distance to the main road at the 10–100 m scale.
- Snippets mention a Hue (2024) study (200 plots, R² 0.78, road width attached to the plot among 5 factors) and a Hoi An mass-appraisal study pricing alley land separately. Neither was opened.
- Other noise figures in snippets were not opened: a Hamburg condominium study at −0.23% per dB and a review range of 0.08–2.22% per dB.
- No viewshed-based (GIS) view variable with out-of-sample ML evaluation was verified.
