# SAP-RPT-1 / RPT1 Capabilities, Access, and DAR Mapping

## What exactly is SAP-RPT-1 / RPT1 in SAP's product lineup?

### Takeaway
SAP-RPT (Relational Pretrained Transformer; pronounced “rapid”) is SAP’s table-native tabular foundation model family for classification and regression on structured business data; it is consumed via Generative AI Hub on SAP AI Core (extended plan), not as a standalone DAR-style BTP ML service.

### Cited Findings
- RPT stands for Relational Pre-Trained Transformer; SAP asks that it be pronounced “rapid” / “rapid one” — [Welcome SAP-RPT-1! (SAP Community)](https://community.sap.com/t5/artificial-intelligence-blogs-posts/welcome-sap-rpt-1-what-is-it-how-can-you-try-it-out/ba-p/14289556); [SAP Open Source Report 2025](https://d.dam.sap.com/x/4aribNQ/SAP_Open_Source_Report_2025.pdf?inline=true&rc=19)
- Official product page: SAP-RPT is a fully managed relational pretrained transformer using in-context learning for predictive insights from structured business data — [SAP-RPT product page](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Help Portal definition: SAP-RPT-1 is a relational pretrained transformer for relational/structured data; Relational Foundation Models (RFMs) process tabular/relational data; pretrained and needs no additional training/fine-tuning — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- Announced at SAP TechEd 2025 (Berlin); Philipp Herzig (SAP CTO) framed it as replacing traditional ML (XGBoost/Random Forest) for tabular prediction with one foundation model — [Welcome SAP-RPT-1!](https://community.sap.com/t5/artificial-intelligence-blogs-posts/welcome-sap-rpt-1-what-is-it-how-can-you-try-it-out/ba-p/14289556); [A New Paradigm for Enterprise AI (Herzig)](https://community.sap.com/t5/technology-blog-posts-by-sap/a-new-paradigm-for-enterprise-ai-in-context-learning-for-relational-data/ba-p/14260221)
- Product placement: available in Generative AI Hub Model Library inside SAP AI Launchpad / SAP AI Core; accessed via `foundation-models` scenario and executable ID `aicore-sap` — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md); [Strategic Prediction with SAP RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Generative AI Hub itself is available only with the SAP AI Core **extended** service plan — [Set up Generative AI Hub tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-provisioning); [SAP AI Core Help PDF](https://help.sap.com/doc/c31b38b32a5d4e07a4488cb0f8bb55d9/CLOUD/en-US/f17fa8568d0448c685f2a0301061a6ee.pdf)
- Version lineage (Learning site): SAP-RPT-1 first released Q4 2025; SAP-RPT-1.5 July 2026; SAP-RPT-1.6 September 2026; SAP-RPT-1 scheduled for retirement 31 Dec 2026 — [Introducing the SAP-RPT Model (SAP Learning)](https://learning.sap.com/courses/ai-powered-data-modeling-with-sap-hana-cloud/introducing-the-sap-rpt-model_a1aaa7e4-4cbf-4fd8-b021-1a4fba64e5fc)
- Community getting-started blog (updated): as of 7 Sep 2026, SAP-RPT-1.6 model variants released; models are generally available — [SAP-RPT Getting Started](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- Product page states “SAP-RPT-1.6 is now generally available” via AI Core model library — [SAP-RPT product page](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Research architecture underpinning RPT is ConTextTab (NeurIPS); open-source/research variant `sap-rpt-1-oss` on GitHub/Hugging Face — [Herzig blog](https://community.sap.com/t5/technology-blog-posts-by-sap/a-new-paradigm-for-enterprise-ai-in-context-learning-for-relational-data/ba-p/14260221); [SAP Open Source Report 2025](https://d.dam.sap.com/x/4aribNQ/SAP_Open_Source_Report_2025.pdf?inline=true&rc=19)
- Adjacent tabular models on Business AI Platform (not RPT): TabPFN (`tabpfn-3.5-plus`), plus HANA APL/PAL classical ML — [Tabular AI Models which one to use](https://community.sap.com/t5/technology-blog-posts-by-sap/tabular-ai-models-in-sap-business-ai-platform-which-one-to-use/ba-p/14513432)
- Consumption paths: (A) direct REST on AI Core deployment `/predict`; (B) Tabular AI orchestration workflow (recommended for production); (C) HANA Cloud SQL via `AI_TABULAR_PREDICTION` calling AI Core — [Predictive & Tabular AI architecture guide](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai); [SAP Learning HANA path](https://learning.sap.com/courses/ai-powered-data-modeling-with-sap-hana-cloud/introducing-the-sap-rpt-model_a1aaa7e4-4cbf-4fd8-b021-1a4fba64e5fc); [TechEd 2026 DA262 exercise](https://github.com/SAP-samples/teched2026-DA262/blob/main/exercises/ex2/README.md)

### Inferences
- For stakeholder conversations, frame RPT as a **Generative AI Hub / AI Core foundation model**, not a Cloud Foundry “AI Business Services” successor with the same service shape as DAR.
- Prefer **SAP-RPT-1.6** (or 1.6-large) for new work; treat original `sap-rpt-1-small/large` as legacy if still present in docs/tutorials.

### Gaps
- Exact Discovery Center service SKU/name string for “SAP-RPT” as a separate entitlement was not found; access appears to ride AI Core extended + model deployment rather than a distinct RPT entitlement.
- Official Help Portal HTML URLs sometimes differ from the SAP-docs GitHub mirror; content cited from the mirror should be cross-checked against live help.sap.com when binding contracts.

---

## How does RPT-1 differ from classic DAR supervised training?

### Takeaway
DAR is a classic upload → train → deploy → infer ML service for attribute classification/prediction; RPT is a pretrained in-context learner that predicts from example rows in the request with no task-specific training job—SAP explicitly names SAP-RPT-1 as the DAR alternative after DAR’s Eligible Cloud Services removal.

### Cited Findings
- DAR description: uses free text, numbers, categories to classify entities and predict missing numerical attributes; features include manage training data, manage ML model, classify, predict — [DAR Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- DAR deprecation: removed from Eligible Cloud Services on **31 March 2026**; available until end of current subscription term; not available for renewals after removal; SAP alternative: “consider using SAP-RPT-1 from SAP AI Core” — [DAR Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf); [BTP Trial DAR Q&A](https://community.sap.com/t5/technology-q-a/sap-btp-deprecation-of-data-attribute-recommendation-for-btp-trial/qaq-p/14401645)
- DAR trial region decommission: from 1 Dec 2026, DAR unavailable in us10 trial (and sa30 production) — [DAR Help PDF What’s New](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- RPT: “doesn’t need additional training or fine-tuning”; predictions from context examples in one API call — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- In-context learning: labeled historical rows = context; query rows mark targets with `[PREDICT]`; data ephemeral (not stored / not used to modify weights) — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/); [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- Integration Suite blog explicitly revisits an earlier DAR-style routing scenario with SAP-RPT-1 after planned DAR deprecation — [Decision Logic Modernization using SAP-RPT-1](https://community.sap.com/t5/technology-blog-posts-by-sap/decision-logic-modernization-in-sap-integrations-using-sap-rpt-1-for/ba-p/14329617)
- Architecture difference: table-native 2D attention (cross-row + cross-column) vs LLM linear token sequence; modality-specific embeddings (text/date/numeric) — [Herzig blog](https://community.sap.com/t5/technology-blog-posts-by-sap/a-new-paradigm-for-enterprise-ai-in-context-learning-for-relational-data/ba-p/14260221); [arxiv practitioner evaluation](https://arxiv.org/pdf/2602.19237)
- Supported RPT tasks confirmed as **classification** and **regression** only (not free-text generation) — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md); [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- DAR workflow required dataset upload, training job, model deployment, then inference; RPT workflow requires model deployment once, then per-request context+query payload — [DAR Help PDF API sections](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf); [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)

### Inferences
- DAR “attribute recommendation” ≈ RPT **classification** of categorical attributes (and **regression** for numeric attributes).
- DAR’s free-text-heavy product classification may map less cleanly: RPT is tabular-native; long free-text cells have length limits and are not LLM-style NLP.
- Operational cost shifts from training compute + model lifecycle management to **per-inference context size** (Capacity Units).

### Gaps
- No official SAP migration cookbook mapping DAR dataset schemas / scenario types 1:1 onto RPT payloads was found.
- Independent arxiv evaluation of OSS variant is not an SAP primary source and reports mixed results vs GBDT on some tasks; treat as external signal only — [arxiv PDF](https://arxiv.org/pdf/2602.19237)

---

## How do you activate or try RPT-1 in a trial account? What entitlements/services are required?

### Takeaway
Three documented try paths exist: (1) free public **RPT Playground** at rpt.cloud.sap (fastest); (2) SAP AI Core / Generative AI Hub with **extended** plan + AI Launchpad deploy; (3) SAP AI Core 30-day basic trial / BTP trial—product FAQ claims AI Core trial works, but GenAI Hub/RPT productive path requires extended plan and trial availability can be offline.

### Cited Findings

#### Path A — Free playground (no BTP entitlements)
- Free test at SAP-RPT playground; upload CSV or use samples; multi-class classification and numerical regression — [SAP-RPT product FAQ](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Playground URL and token: sign in at https://rpt.cloud.sap, create token in Settings; `POST https://rpt.cloud.sap/api/predict` — [Welcome blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/welcome-sap-rpt-1-what-is-it-how-can-you-try-it-out/ba-p/14289556); [sap-rpt-samples playground README](https://github.com/SAP-samples/sap-rpt-samples/tree/main/rpt-playground)
- SAP employee answer for DAR trial users: “SAP-RPT-1 can be tested for free at the SAP RPT playground available at https://rpt.cloud.sap” — [BTP DAR deprecation Q&A](https://community.sap.com/t5/technology-q-a/sap-btp-deprecation-of-data-attribute-recommendation-for-btp-trial/qaq-p/14401645)

#### Path B — Generative AI Hub / AI Core (documented production path)
- Prerequisite: working AI Core instance under **extended** plan; use AI Launchpad; deploy from Generative AI Hub Model Library — [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- Tutorial prerequisites: BTP account (commercial or Advanced Trial), create AI Core instance with plan **extended**, create service key, set up AI Launchpad — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Entitlement guidance (practitioner blog): add SAP AI Core **Extended** and SAP AI Launchpad; free tier has significant model/quota restrictions — [Generative AI Hub Practitioner Setup Guide](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-generative-ai-hub-a-practitioner-s-setup-guide/ba-p/14344910)
- Learning course: “SAP RPT models require the SAP AI Core Extended service plan” — [Model Selection and SAP RPT Models](https://learning.sap.com/courses/sap-generative-ai-developer/model-selection-and-sap-rpt-models_fc90be3c-9f39-4e90-a5d7-9bf92152156f)
- Concrete deploy steps: AI Launchpad → Generative AI Hub → Model Library → search `sap-rpt-1` / 1.6 variants → Deploy → wait Running → copy Deployment ID/URL — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/); [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- API deploy path: `foundation-models` scenario, `executableId: aicore-sap`, `modelName: sap-rpt-1-small` or `sap-rpt-1-large` (or later 1.6 names), version `latest` — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- Samples require AI Core extended + model deployment — [SAP-samples/sap-rpt-samples](https://github.com/SAP-samples/sap-rpt-samples)

#### Path C — AI Core / BTP trial
- Product FAQ: can test free at playground **or through the SAP AI Core trial** — [SAP-RPT product FAQ](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- AI Core free service plan discontinued; alternative is 30-day free trial including Generative AI hub — [SAP AI Core Help PDF](https://help.sap.com/doc/c31b38b32a5d4e07a4488cb0f8bb55d9/CLOUD/en-US/f17fa8568d0448c685f2a0301061a6ee.pdf)
- AI Core trial landing page: 30-day basic trial; **note at fetch time: “Our trial environment is temporarily offline”** — [AI Core Trial page](https://www.sap.com/products/artificial-intelligence/core-ai-trial.html)
- TechEd tutorial for AI Core Basic Trial registration flow — [Setup SAP AI Core Basic Trial](https://developers.sap.com/tutorials/teched2026-aicore-basic-trial)
- Standard BTP Trial entitlement management tutorial exists, but does not specifically guarantee RPT model availability — [Manage Entitlements on SAP BTP Trial](https://developers.sap.com/tutorials/cp-trial-entitlements/)

#### Documented activation checklist (AI Core path)
1. BTP global/subaccount with entitlements for **SAP AI Core (extended)** and **SAP AI Launchpad**
2. Create AI Core instance (extended) + service key
3. Subscribe/open AI Launchpad; connect to AI Core
4. Generative AI Hub → Model Library → deploy desired RPT variant
5. Call `POST .../v2/inference/deployments/<DEPLOYMENT_ID>/predict` with OAuth from service key  
Sources: [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/); [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)

### Inferences
- For stakeholder demos tomorrow: use **rpt.cloud.sap** first; do not block on BTP entitlements.
- For a Mygo HANA recommendation PoC: plan on **AI Core extended** (commercial/PAYG) plus optional HANA Cloud `AI_TABULAR_PREDICTION`; treat generic BTP Trial availability of RPT as uncertain.

### Gaps
- No primary source found that lists exact BTP Trial quota for `sap-rpt-1.6` model names region-by-region.
- AI Core trial page was offline when fetched; whether RPT models are included in the 30-day basic trial model list was not independently verified in Help Portal model catalog for trial tenants.
- Region availability points to an SAP Note in blogs but the Note number was not captured in full text snippets.

---

## What input data format does it expect (tabular CSV, features, labels)?

### Takeaway
RPT expects a **tabular prompt**: context rows (fully labeled examples) plus query rows with target cells set to a placeholder (default `[PREDICT]`); JSON rows/columns (or CSV in playground), optional `data_schema` dtypes, and `prediction_config.target_columns` with `task_type` classification|regression.

### Cited Findings
- Request shape: `prediction_config.target_columns[]` with `name`, `prediction_placeholder`, `task_type`; `index_column`; `rows` array; optional `data_schema` (`string`/`numeric`/`date`); optional `explanations` — [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- Provide exactly one of `rows` or `columns` — [Python SDK RPTRequest docs](https://sap.github.io/ai-sdk/api-python/_autogen/gen/gen_ai_hub.proxy.native.sap.models.html)
- Dates: if schema provided, model accepts `YYYY-MM-DD` and `YYYYMMDD` for date type — [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- Semantic column names improve accuracy (marketing/tutorial claim framed as capability) — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Playground UI: CSV only, max 5 MB / 2,048 rows / 100 columns for upload — [Playground limits](https://rpt.cloud.sap/docs/limits)
- Playground Predict API: min 2 context rows, max 100,000 context rows input (2,048 forwarded to base model unless large/TCR path); max 512 query rows; max 10 target columns; max cell string 1,000 chars — [Playground limits](https://rpt.cloud.sap/docs/limits)
- Model card 1.6: gzip JSON or Parquet for 1.6 / 1.6-large; TCR uses proprietary data-source path — [Model Card SAP-RPT-1.6 PDF](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19)
- Response: predictions with confidence (classification) or confidence_interval (regression); optional explanations (column scores + relevant context rows); caveats that explanations are model internals, not causality — [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)
- Inference URL pattern on AI Core: `https://<AI_API_BASE_URL>/v2/inference/deployments/<DEPLOYMENT_ID>/predict` — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- HANA path: context table + predict table passed into `SYS.AI_TABULAR_PREDICTION` with JSON `CONFIGURATION` for target columns — [TechEd DA262 ex2](https://github.com/SAP-samples/teched2026-DA262/blob/main/exercises/ex2/README.md)

### Inferences
- For material master in HDB: extract a flat feature table (MATNR + attributes of interest) into context/query tables; do not send raw nested BOM/structures without flattening.
- Treat `index_column` as the join key back to HANA rows (e.g., MATNR or a surrogate ID), not as a predictive feature.

### Gaps
- Official max payload size / timeout for AI Core `/predict` (vs playground) not fully extracted from Help Portal in this pass.
- Exact Parquet schema requirements beyond model-card mention were not detailed in fetched pages.

---

## Can it do zero-shot / few-shot prediction of missing attributes or recommend materials?

### Takeaway
Confirmed: few-shot / in-context prediction of missing categorical or numeric attributes (DAR-like). Not confirmed as a dedicated recommender/retrieval engine: “recommend materials” must be reformulated as classification (high-cardinality risk) or a multi-step architecture around RPT.

### Cited Findings
- In-context learning with labeled examples at inference; min **2** complete context rows — [SAP Learning RPT intro](https://learning.sap.com/courses/ai-powered-data-modeling-with-sap-hana-cloud/introducing-the-sap-rpt-model_a1aaa7e4-4cbf-4fd8-b021-1a4fba64e5fc); [Playground limits](https://rpt.cloud.sap/docs/limits)
- Multi-target: up to **10** target columns in one call — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md); [Model Card 1.6](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19)
- Handles nulls/incomplete rows (tutorial capability table: “Missing data resilience”) — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Classification class-count guidance (not hard limits): original 1.x small ~256 / large ~1024; 1.6 ~250 / 1.6-large ~5000 recommended — [SAP AI Core Help: SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md); [Model Card 1.6](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19)
- Product page marketing: “classification, regression, time-series analysis, and forecasting” — [SAP-RPT product page](https://www.sap.com/products/artificial-intelligence/sap-rpt.html); playground also documents a separate `/api/forecast` endpoint — [Playground predict docs](https://rpt.cloud.sap/docs/api/predict); [Playground limits Forecast API](https://rpt.cloud.sap/docs/limits)
- No primary SAP source found describing native collaborative filtering, embedding retrieval, or “top-N material recommendation” as a first-class RPT task.
- Architecture guide example is lead-time prediction (regression), not SKU recommendation — [Predictive & Tabular AI guide](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai)
- Integration example uses RPT **classification** to choose optimal 3PL partner from historical labeled deliveries — [Decision Logic Modernization blog](https://community.sap.com/t5/technology-blog-posts-by-sap/decision-logic-modernization-in-sap-integrations-using-sap-rpt-1-for/ba-p/14329617)

### Inferences
- **Missing material attributes** (e.g., material group, plant-specific views, valuation class): strong DAR→RPT fit via classification/regression + context rows sampled from HANA material master.
- **Suggest material numbers**: only viable if the candidate set is a manageable class set (or you pre-filter candidates and ask RPT to pick/rank among few options). Predicting arbitrary MATNR from a million-SKU catalog as one classification head is likely outside recommended class counts — **speculation based on published class-count guidance**.
- True retrieval (“find similar materials”) is more likely HANA vector/similarity search or classical matching, optionally with RPT filling attributes afterward — **architectural speculation**.

### Gaps
- No official SAP sample for material-number recommendation / product matching with RPT was found.
- Whether classification returns a ranked top-k of class probabilities (beyond primary prediction) was not confirmed from fetched payload examples (examples show a prediction + confidence per target).

---

## Official samples, notebooks, blogs, and developer tutorials?

### Takeaway
Strong official developer surface exists: SAP Developers tutorial, Architecture Center golden path, Community getting-started blogs, SAP-samples GitHub (Bruno + playground notebook), Cloud SDK for AI (JS/Python), TechEd HANA SQL exercise, and model cards.

### Cited Findings
- Tutorial: “Strategic Prediction with SAP RPT-1: A Comprehensive Guide” — [developers.sap.com](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Concept hub page aggregating tutorials — [SAP-RPT-1 Relational Foundation Model concept](https://developers.sap.com/concepts/sap-rpt-1-relational-foundation-model/)
- Architecture Center: Predictive & Tabular AI with SAP-RPT-1 — [architecture.learning.sap.com](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai)
- Community: Welcome / Getting Started / Herzig paradigm / Integration Suite modernization / Tabular model comparison — [Welcome](https://community.sap.com/t5/artificial-intelligence-blogs-posts/welcome-sap-rpt-1-what-is-it-how-can-you-try-it-out/ba-p/14289556); [Getting Started](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171); [Herzig](https://community.sap.com/t5/technology-blog-posts-by-sap/a-new-paradigm-for-enterprise-ai-in-context-learning-for-relational-data/ba-p/14260221); [Integration](https://community.sap.com/t5/technology-blog-posts-by-sap/decision-logic-modernization-in-sap-integrations-using-sap-rpt-1-for/ba-p/14329617); [Which tabular model](https://community.sap.com/t5/technology-blog-posts-by-sap/tabular-ai-models-in-sap-business-ai-platform-which-one-to-use/ba-p/14513432)
- GitHub samples: [SAP-samples/sap-rpt-samples](https://github.com/SAP-samples/sap-rpt-samples) (Bruno collections under `/sap-rpt-1.6`, playground notebook); related AI Core samples referenced in tutorial: [SAP-samples/aicore-genai-samples](https://github.com/SAP-samples/aicore-genai-samples/tree/main/genai-sample-apps)
- TechEd HANA: [SAP-samples/teched2026-DA262 ex2](https://github.com/SAP-samples/teched2026-DA262/blob/main/exercises/ex2/README.md)
- SDKs: JS Tabular AI RPT docs — [sap.github.io/ai-sdk JS RPT](https://sap.github.io/ai-sdk/docs/js/tabular-ai/rpt); Python `RPTClient` / `RPTRequest` — [Python SDK](https://sap.github.io/ai-sdk/api-python/_autogen/gen/gen_ai_hub.proxy.native.sap.models.html); tutorial covers Python + JS + Bruno — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Best-practices access page — [btp-ai-bp.docs.sap Access to SAP RPT Model](https://btp-ai-bp.docs.sap/docs/technical-view/ai-services/sap-rpt)
- Model card: [SAP-RPT-1.6 Model Card](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19); listing page [sap.com documents](https://www.sap.com/documents/1335823)
- Playground API docs — [rpt.cloud.sap/docs/api/predict](https://rpt.cloud.sap/docs/api/predict)
- Research paper / architecture name ConTextTab referenced from product resources — [SAP-RPT product page](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)

### Inferences
- Start PoC with playground notebook + Bruno collection, then move to AI Core deployment + HANA `AI_TABULAR_PREDICTION` for material-master data locality.

### Gaps
- Discovery Center mission/booster specifically titled for RPT was not located in search results (GenAI Hub provisioning tutorial/booster exists for AI Core generally).

---

## Pricing / commercial availability / preview vs GA as of late 2025 / 2026?

### Takeaway
SAP-RPT commercial models are GA on Generative AI Hub (1.x late 2025; 1.6 GA by Sep 2026 per SAP sources). Pricing is consumption via SAP AI Core Capacity Units; free evaluation via playground (and claimed AI Core trial). Original SAP-RPT-1 retirement date 31 Dec 2026 appears in Learning content.

### Cited Findings
- GA statements: “Our SAP-RPT models are now generally available” (Dec 2025 getting-started, later updated for 1.6) — [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171); “SAP-RPT-1.6 is now generally available” — [product page](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Timeline: announced TechEd 2025; Herzig post said planned GA on generative AI hub Q4 2025 — [Herzig blog](https://community.sap.com/t5/technology-blog-posts-by-sap/a-new-paradigm-for-enterprise-ai-in-context-learning-for-relational-data/ba-p/14260221)
- Versions: 1 (Q4 2025), 1.5 (Jul 2026), 1.6 (Sep 2026); retire original SAP-RPT-1 by 31 Dec 2026 — [SAP Learning](https://learning.sap.com/courses/ai-powered-data-modeling-with-sap-hana-cloud/introducing-the-sap-rpt-model_a1aaa7e4-4cbf-4fd8-b021-1a4fba64e5fc)
- Open-source/non-commercial: Hugging Face/GitHub; commercial via AI Core model library — [product FAQ](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Cost estimation: SAP AI Core cost calculator for GenAI — [Help SAP-RPT-1 Costs](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md); calculator URL https://ai-core-calculator.cfapps.eu10.hana.ondemand.com/uimodule/index.html#/gen
- Service Description Guide: AI Core Extended usage metric Capacity Unit; Generative AI Hub tokens listed at 1 GenAI Token = 1.9038 CU (general GenAI metering; RPT may meter differently by cells) — [BTP Service Description Guide v8-2026 PDF](https://assets.cdn.sap.com/agreements/product-use-and-support-terms/service-description-guides/sap-business-technology-platform-service-description-guide-english-v8-2026.pdf)
- Worked CU examples for RPT context sizes (SAP Community blog using cost calculator): e.g., 707×42 context cells ≈ 1.44 CU (`sap-rpt-1.6`) vs 4.26 CU (`sap-rpt-1.6-large`) vs 21.28 CU (large deep) — [Tabular AI Models which one to use](https://community.sap.com/t5/technology-blog-posts-by-sap/tabular-ai-models-in-sap-business-ai-platform-which-one-to-use/ba-p/14513432)
- Variants commercially positioned as base (latency/throughput) vs large (accuracy) — [product page](https://www.sap.com/products/artificial-intelligence/sap-rpt.html); [Model Card 1.6](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19)

### Inferences
- Budget PoCs around **context-cell volume**, not DAR training-job hours; prefer `sap-rpt-1.6` base for medium complexity before paying for large/deep.
- Marketing “up to 2X / 3.5X prediction quality” claims on the product page are value-management estimates with footnotes—not independent benchmarks — [product page footnote](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)

### Gaps
- Exact Capacity Unit formula specifically for RPT prediction cells vs GenAI tokens was not fully extracted from the Service Description Guide in this pass (guide is large; community blog uses calculator outputs).
- List price / CU rate card for customers varies by contract; no single public dollar price found.

---

## Any other SAP products people confuse with "RPT1" that we should rule out?

### Takeaway
Within SAP AI, RPT/RPT-1 means Relational Pretrained Transformer (“rapid one”). Rule out: LLMs in Generative AI Hub, TabPFN, HANA APL/PAL, ConTextTab (research name), and casual confusion with “rapid”/report acronyms—no competing current SAP cloud product named RPT1 for material recommendation was found.

### Cited Findings
- Official expansion: Relational Pre-Trained Transformer; pronunciation “rapid one” — [Welcome blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/welcome-sap-rpt-1-what-is-it-how-can-you-try-it-out/ba-p/14289556); [Open Source Report 2025](https://d.dam.sap.com/x/4aribNQ/SAP_Open_Source_Report_2025.pdf?inline=true&rc=19)
- Explicitly **not** an LLM / not text generation — [SAP Learning](https://learning.sap.com/courses/ai-powered-data-modeling-with-sap-hana-cloud/introducing-the-sap-rpt-model_a1aaa7e4-4cbf-4fd8-b021-1a4fba64e5fc); [Learning: Model Selection](https://learning.sap.com/courses/sap-generative-ai-developer/model-selection-and-sap-rpt-models_fc90be3c-9f39-4e90-a5d7-9bf92152156f)
- Separate tabular foundation model on same platform: **TabPFN** (`tabpfn-3.5-plus`) — [Tabular AI Models blog](https://community.sap.com/t5/technology-blog-posts-by-sap/tabular-ai-models-in-sap-business-ai-platform-which-one-to-use/ba-p/14513432)
- Classical ML alternatives on HANA: APL (XGB), PAL (HGBT)—not RPT — [same blog](https://community.sap.com/t5/technology-blog-posts-by-sap/tabular-ai-models-in-sap-business-ai-platform-which-one-to-use/ba-p/14513432)
- Research name **ConTextTab** is the architecture/paper behind RPT, not a separate commercial SKU — [Herzig blog](https://community.sap.com/t5/technology-blog-posts-by-sap/a-new-paradigm-for-enterprise-ai-in-context-learning-for-relational-data/ba-p/14260221); [product page ConTextTab mention](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- OSS variant naming: `sap-rpt-1-oss` / playground vs commercial `sap-rpt-1*` / `sap-rpt-1.6*` on AI Core — [Welcome blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/welcome-sap-rpt-1-what-is-it-how-can-you-try-it-out/ba-p/14289556); [product FAQ](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Searches for other SAP “RPT1” products (report tools, rapid application acronyms) did not surface an alternate current SAP BTP service with that product code competing for this use case; primary hits all resolve to the Relational Pretrained Transformer.

### Inferences
- If a stakeholder says “RPT1” in an SAP MM/recommendation context in 2026, they almost certainly mean SAP-RPT—not DAR, not an LLM, not TabPFN.
- Still clarify version (**1.6** vs retired **1**) and path (playground vs AI Core vs HANA SQL).

### Gaps
- Exhaustive SAP transaction-code / ABAP report namespace collision check was not performed; low relevance for BTP AI entitlement discussions.

---

## Mapping a DAR-style attribute recommendation workflow onto RPT-1 (material master / HANA)

### Takeaway
Map DAR’s train-and-infer attribute prediction to RPT in-context classification/regression over material-master feature tables from HANA; use playground for feasibility, AI Core (optionally Tabular AI orchestration or `AI_TABULAR_PREDICTION`) for production—reframe “recommend material number” carefully due to class-cardinality limits.

### Cited Findings
- SAP states DAR alternative is SAP-RPT-1 on AI Core — [DAR Help](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- DAR capabilities to map: classify entities; predict missing numerical attributes — [DAR Help](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- RPT substitutes with classification + regression in-context — [Help SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- Production recommendation: Tabular AI orchestration with data sources including **HANA Data Lake Files** (and S3); auto context selection — [Architecture guide](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai)
- In-DB path for HANA Cloud: `AI_TABULAR_PREDICTION` remote to AI Core (available QRC 2/2026 per community; TechEd exercise) — [HANA RPT Q&A](https://community.sap.com/t5/technology-q-a/not-able-to-find-way-to-use-rpt-in-hana-cloud/qaq-p/14397003); [DA262 ex2](https://github.com/SAP-samples/teched2026-DA262/blob/main/exercises/ex2/README.md)
- Context selection guidance: random subsample often enough; stratified sampling for high class count / drift — [Getting Started blog](https://community.sap.com/t5/artificial-intelligence-blogs-posts/sap-rpt-a-step-by-step-guide-on-getting-started/ba-p/14290171)

### Inferences (workflow mapping — clearly labeled as mapping guidance)
| DAR step | RPT analogue |
| --- | --- |
| Upload dataset | Extract tabular features from HANA (CSV/JSON/Parquet or temp tables) |
| Train model | Not required; assemble context rows (labeled history) |
| Deploy model | Deploy RPT foundation model once in AI Core |
| Classify / predict attributes | `/predict` with `[PREDICT]` on target attribute columns |
| Model lifecycle / retraining | Refresh context sampling when data drifts; no weight update |
| Recommend material number | Reformulate: predict attributes **or** classify among pre-filtered candidates; not native retrieval |

### Gaps
- No SAP reference architecture specifically titled “material master attribute recommendation with RPT.”
- Whether on-prem HANA (non-Cloud) can call the same SQL procedure was not documented in fetched sources (examples are HANA Cloud).

---

## Confirmed model limits cheat-sheet (for engineering)

### Takeaway
Limits differ by generation (original 1.x vs 1.6) and by playground vs AI Core; use 1.6 model card + Help for production design.

### Cited Findings
- **Original sap-rpt-1-small / large** (Help): context 2,048 / 65,536 rows; columns 100 / 256; recommended classes 256 / 1024; **128** prediction rows; **10** target columns — [Help SAP-RPT-1](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- **SAP-RPT-1.6 / 1.6-large / TCR** (Model Card 2026-08-30): context 2,048 / 65,536 / unlimited; columns 100 / 256 / 100; prediction rows 512 / 512 / 32; recommended classes ~250 / ~5000 / unlimited; up to 10 target columns — [Model Card 1.6](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19)
- Tutorial still lists older 128 prediction-row limit for “RPT-1” in places — [Strategic Prediction tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/); **contradicted for 1.6** by model card / playground (512) — [Model Card 1.6](https://d.dam.sap.com/x/DAQr1bG/Model_Card_SAP-RPT-1.6.pdf?inline=true&rc=19); [Playground limits](https://rpt.cloud.sap/docs/limits)

### Inferences
- Prefer Model Card 1.6 numbers when designing against current GA models; treat older tutorial limits as version-specific.

### Gaps
- Live Help Portal page for `sap-rpt-1.6` executable model names was not fetched in full HTML form (model card + community blog used as primary for 1.6).
