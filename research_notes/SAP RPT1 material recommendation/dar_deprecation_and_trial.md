# SAP Data Attribute Recommendation (DAR)

Research compiled from official SAP Help Portal (PDF dated 2026-10-30), SAP Developer Center tutorials, SAP Community posts (2025–2026), and related SAP AI documentation. Notes distinguish trial vs productive entitlements and flag conflicts where sources disagree.

## What problem does DAR solve (classification/recommendation of missing attributes)?

### Takeaway
DAR is an SAP AI Business Service on BTP that trains ML models on tabular historical data to classify records into categories and/or predict missing numerical attributes—explicitly including material-class suggestions, commodity codes, master-data consistency, and product price estimation.

### Cited Findings
- DAR “uses free text, numbers and categories as input to classify entities such as products, stores and users into multiple classes and also to predict the value of missing numerical attributes in your data records,” e.g. classify incoming product information and predict commodity prices from description. — [What Is Data Attribute Recommendation? (Help Portal)](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation); [Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Stated product benefits: automate/speed up data management; reduce errors and manual effort; increase data consistency and accuracy. — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation)
- Official use cases include: suggestions of material class and characteristics for new material requests; international trade commodity code predictions; solving master data inconsistencies; price estimation from product description. — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation)
- Architecture apps: **Data Manager** (training data), **Model Manager** (train/deploy models), **Inference** (classify/predict). Environments: Cloud Foundry and Kyma; multitenancy supported. — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation)
- Training data is tabular CSV only; column types: `CATEGORY`, `NUMBER`, `TEXT` (UTF-8). Dataset schema separates **features** (inputs) vs **labels** (predicted fields). — [Help PDF – What kinds of training data / Concepts](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Tutorial business framing: creating product master data and classifying into correct category/hierarchy is manual; DAR learns from historical products to suggest categories with confidence, automating master-data creation; same idea applies to transactional missing fields. — [Upload Data to DAR tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html)
- Model templates (classification/regression): AutoML `188df8b2-795a-48c1-8297-37f37b25ea00`; Generic multi-label multi-class `223abe0f-3b52-446f-9273-f3ca39619d2c`; Hierarchical `d7810207-ca31-4d4d-9b5a-841a644fd81f` (recommended for product hierarchy); Regression `bdbcd699-4419-40a5-abb8-e7ad43dde49b`. — [Help PDF – Model Templates](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Business blueprints (task-specific): Invoice Object Recommendation (IOR) `4788254b-0bad-4757-a67f-92d5b55f322d`; Sales Order Completion (SOC) `9d15125d-2b7b-4136-8872-1ddd337cf36f`. — [Help PDF – Business Blueprints](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Overlapping features/labels supported for autocomplete-style fill-in of any missing field. — [Help PDF – Upload Dataset / AI API](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)

### Inferences
- For material-master work, DAR is primarily a **supervised attribute-filling / classification** service (not item-to-item collaborative filtering). Hierarchical template maps cleanly to product/material taxonomies; Generic/AutoML fit flat attributes (e.g. MATKL); Regression fits numeric MM fields (price, dimensions).
- Official “material class and characteristics” language indicates SAP positioned DAR for MM/MDG-adjacent master-data enrichment, not only e-commerce categorization.

### Gaps
- Help does not publish a canonical mapping of SAP MM field names (MATNR, MATKL, MTART, etc.) to DAR schemas; MM mapping comes from community/MDG blogs rather than Help Portal field catalogs.
- Discovery Center live catalog page for DAR was not successfully retrieved in this research pass (catalog searches redirected to other services).

## What does the tutorial teach step by step?

### Takeaway
The Developer Center path trains a hierarchical product-category model on a Best Buy sample: authorize → schema → dataset → CSV upload/validate → training job → model metrics → deploy; the linked `#a1f58b78-4ce2-4454-b70e-7198df5e26ed` tutorial is specifically the train-and-deploy stage after data upload.

### Cited Findings
- Target tutorial: [Use Data Attribute Recommendation to Train a Machine Learning Model](https://developers.sap.com/tutorials/cp-aibus-dar-model.html) (anchor referenced by assignment: `#a1f58b78-4ce2-4454-b70e-7198df5e26ed`). Teaches creating a training job and deploying the resulting model via Postman against a DAR service instance. — [cp-aibus-dar-model](https://developers.sap.com/tutorials/cp-aibus-dar-model.html)
- Prerequisite context: uses data uploaded in [Upload Data to DAR](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html); business case = learn patterns between product information and product categories. — [cp-aibus-dar-model](https://developers.sap.com/tutorials/cp-aibus-dar-model.html)
- **Step-by-step in train/deploy tutorial:**
  1. **Create a training job** — Postman folder `Train Job` → `Create new Job`; status starts `PENDING`; returns `modelName`.
  2. **See training job status** — `Get Job by id`; status progresses `PENDING` → `RUNNING` → `SUCCEEDED` (sample data ~5 minutes; free tier may take hours).
  3. **See ML model details** — `Get Model by name`; response includes validation results / **accuracy**.
  4. **Deploy model** — folder `Deploy Model` → `Deploy Model by name`; status starts `PENDING`.
  5. **See deployment status** — `Get Deployment by id` until `SUCCEEDED`; model then ready to classify records.
  6. Self-check: enter `modelName` from responses. — [cp-aibus-dar-model](https://developers.sap.com/tutorials/cp-aibus-dar-model.html)
- **Preceding upload tutorial steps:**
  1. Get OAuth access token (`Get Authorization`).
  2. Create dataset schema (features: description TEXT, manufacturer CATEGORY, price NUMBER; labels: three hierarchy category levels).
  3. List dataset schemas.
  4. Create dataset (status `NO_DATA`).
  5. Upload Best Buy sample CSV as binary → status `VALIDATING`.
  6. Poll dataset until `SUCCEEDED` before training. — [cp-aibus-dar-upload-data](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html)
- Sample dataset: Best Buy product extract (description, manufacturer, price + three category levels); categories present only for training so the model can later predict them from product features alone. — [cp-aibus-dar-upload-data](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html)
- Downstream inference examples (related tutorials/SDK): POST objects with features → predicted category labels with probabilities; regression returns `value`/`std` instead of `value`/`probability`. — [SDK AI API usage tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-sdk-aiapi-usage/); [Regression predict tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-swagger-regression-predict/)

### Inferences
- The official “happy path” for attribute recommendation demos is: **schema → labeled historical CSV → train → deploy → synchronous inference with confidence**, using hierarchical multi-label classification for product taxonomies—the same pattern needed for material master attribute filling.

### Gaps
- The specific HTML anchor `#a1f58b78-4ce2-4454-b70e-7198df5e26ed` was not resolved as a visible section id in the fetched page markdown; content of the train/deploy tutorial was fully retrieved regardless.
- Inference is not part of `cp-aibus-dar-model.html` itself; it is covered in sibling tutorials.

## How do you activate DAR (or previously activate it) on an SAP BTP trial account?

### Takeaway
Historically, trial activation used US East (VA) / `us10`, entitlement **“Data Attribute Recommendation Trial”** with plan **`standard`**, then Marketplace instance + service key (or the “Set up account for Data Attribute Recommendation” booster). Productive/free-tier used entitlement **“Data Attribute Recommendation”** with plan **`free`** or **`standard`**. As of late 2026, new eligibility is removed and trial `us10` instances are being decommissioned.

### Cited Findings
- **Trial vs free-tier naming (exact):**
  - Trial: search entitlements for **“Data Attribute Recommendation Trial”**; add plan **`standard`**. — [Use Trial to Create a Service Instance](https://developers.sap.com/tutorials/cp-aibus-dar-service-instance/)
  - Free tier (enterprise/pay-as-you-go style accounts): search **“Data Attribute Recommendation”**; add plan **`free`** (or `standard` for paid). — [Use Free Tier to Create a Service Instance](https://developers.sap.com/tutorials/cp-aibus-dar-free-service-instance/)
- **Manual trial activation steps (official tutorial):**
  1. Create BTP trial account; subaccount/dev space in **US East (VA)**.
  2. Open Trial cockpit → Go To Your Trial Account → open `trial` subaccount.
  3. Entitlements → confirm “Data Attribute Recommendation Trial”; if missing, Configure Entitlements → Add Service Plans → select Data Attribute Recommendation Trial + **standard** → Save.
  4. Service Marketplace → Data Attribute Recommendation → Create Instance (e.g. `dar-demo`).
  5. Create Service Key (e.g. `dar-demo-key`) for API credentials. — [cp-aibus-dar-service-instance](https://developers.sap.com/tutorials/cp-aibus-dar-service-instance/)
- **Booster path (trial):** Boosters → “Set up account for Data Attribute Recommendation” → Start → Download Service Key; automates entitlements, instance, and key. Fallback is the manual tutorial above. — [Use Trial to Set Up Account for DAR and Get Service Key](https://developers.sap.com/tutorials/cp-aibus-dar-booster-key)
- Help “Trial Scope”: DAR available for trial; activate via Welcome to SAP BTP Trial; CF free trial subject to Free Tier/Trial technical constraints. — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation)
- Service plans (Help): Free (enterprise free tier), Standard (enterprise paid), Standard (for trial accounts). Free tier/trial limits include **2000 record predictions**. Switching Free↔Standard on same subaccount has offboarding rules (14-day wait; data loss). — [Help PDF – Service Plans](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Trial/Free technical limits (global account level; not reset on delete):** dataset schemas 50; datasets 20; dataset size 5 GB; pending jobs 1; trained models 10; simultaneously deployed models 1; record predictions 2000. Trial cold-start latency if inference >1 hour after deploy or after previous call. — [Help PDF §11.1](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Auth: service key provides `url` (API hostname) and `uaa` (`url`/`clientid`/`clientsecret`); JWT via OAuth client credentials; token validity documented as 12 hours for native API Postman flow. — [Help PDF – Get Authorization](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Current blocker:** service removed from Eligible Cloud Services **31 Mar 2026**; AWS **us10** trial region instances removed starting **1 Dec 2026**. — [Help PDF What’s New / Caution](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf); [Community Q&A May 2026](https://community.sap.com/t5/technology-q-a/sap-btp-deprecation-of-data-attribute-recommendation-for-btp-trial/qaq-p/14401645)
- SAP Community accepted answer for trial users after deprecation notice: use **SAP-RPT-1**; free testing at `https://rpt.cloud.sap`. — [Community Q&A](https://community.sap.com/t5/technology-q-a/sap-btp-deprecation-of-data-attribute-recommendation-for-btp-trial/qaq-p/14401645)

### Inferences
- “How to activate on trial” is now mainly **historical procedure**: tutorials still document US East (VA) + Trial entitlement + standard plan, but eligibility removal + us10 decommissioning mean new trial activation should be treated as unavailable/unreliable after Dec 2026.
- Free-tier `free` plan on non-trial global accounts was a separate path from BTP Trial’s “Data Attribute Recommendation Trial / standard” naming—do not conflate entitlement strings.

### Gaps
- No official 2026 post confirming whether residual productive-region trial-like entitlements still appear in Marketplace after Eligible Cloud Services removal; Help still contains a “Trial Scope” section alongside the removal Caution—docs are partially inconsistent on present-tense availability.
- Exact Cloud Foundry service offering technical name / broker id (e.g. `data-attribute-recommendation`) not found as a quoted string in Help extracts reviewed.

## Is DAR deprecated or retiring, and what official guidance exists for successors?

### Takeaway
DAR was removed from SAP’s Eligible Cloud Services list on **31 March 2026**; existing subscriptions run to term end without renewal; SAP’s named alternative is **SAP-RPT-1** (via SAP AI Core / Generative AI Hub), with trial playground `https://rpt.cloud.sap`. Additional hard cut: **us10 trial** and **sa30 production** instances removed from **1 December 2026**.

### Cited Findings
- Official Caution (Help): “The Data Attribute Recommendation service was removed from the list of Eligible Cloud Services on March 31, 2026.” Available until end of current subscription term; not available for renewal terms beginning after removal; maintenance/support until term end; contact account manager; **“As an alternative offering, consider using SAP-RPT-1 from SAP AI Core.”** — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation); [Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Help Portal landing also states DAR “has been removed from the list of Eligible Cloud Services since March, 2026.” — [DAR Help landing](https://help.sap.com/docs/data-attribute-recommendation)
- What’s New (2026-10-30 / available as of 2026-12-01): decommissioning regions **Google Cloud sa30** (production) and **AWS us10 US East (VA)** (trial); existing instances in those regions removed from 1 Dec 2026. — [Help PDF What’s New](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Community confirmation (May 2026): trial users directed to SAP-RPT-1 and RPT playground. — [Community Q&A](https://community.sap.com/t5/technology-q-a/sap-btp-deprecation-of-data-attribute-recommendation-for-btp-trial/qaq-p/14401645)
- Successor positioning (Developer Center, Jul 2026): SAP RPT-1 is a relational foundation model for structured business data using **in-context learning**—labeled context rows teach patterns; rows marked `[PREDICT]` are filled; **no training job**; supports classification (with confidence 0–1) and regression in one API call; variants `sap-rpt-1-small` / `sap-rpt-1-large` via Gen AI Hub. — [Strategic Prediction with SAP RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Metering (while still offered): usage metric Records + Deployed Models; first 5 deployed models without extra model cost; inference in blocks of 1,000 records; SLA 99.7% in BTP Service Description Guide. — [Help PDF Metering](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf); [BTP Service Description Guide v8-2026](https://assets.cdn.sap.com/agreements/product-use-and-support-terms/service-description-guides/sap-business-technology-platform-service-description-guide-english-v8-2026.pdf)
- Secondary/aggregator sources also state removal 31 Mar 2026 and RPT-1 successor; one non-SAP site said “1 April 2026”—prefer official **31 March 2026**. — [Analytics Legends summary](https://analyticslegends.ai/concepts/sap-ai-services-prebuilt-btp/); contradicted date wording in [onedevatlas](https://onedevatlas.dev/artifacts/btp-data-attribute-recommendation)

### Inferences
- Status is stronger than soft deprecation: **commercial eligibility ended 31 Mar 2026**, with region hard-deletes for trial us10 as of Dec 2026—replacement planning should assume DAR is not a viable new build dependency.
- Successor paradigm shift: DAR = train/deploy custom model on uploaded CSV; RPT-1 = foundation model with prompt-like tabular context, no per-use-case training pipeline.

### Gaps
- No public Help page found that maps DAR model templates/APIs feature-by-feature onto RPT-1 APIs (migration cookbook).
- Exact remaining productive-region sunset dates beyond “end of current subscription term” are account-specific (account manager), not published as a single global kill date in Help Caution text.
- Whether Personalized Recommendation and other AI Business Services share the same Eligible Cloud Services removal wave is out of scope except as parallel context in secondary sources.

## What data formats, datasets, and prediction APIs did DAR use?

### Takeaway
DAR consumed CSV datasets described by JSON schemas (features/labels with CATEGORY|NUMBER|TEXT), trained via native Model Manager or AI API (`/model-manager/v2/lm/...`), and scored via `POST /inference/api/v3/models/{model_name}/versions/1` (up to 50 objects, optional `topN`, confidence probabilities for classification).

### Cited Findings
- **Data format:** CSV only; types CATEGORY / NUMBER / TEXT; UTF-8 (BOM supported). Schema JSON with `features[]` and `labels[]` each `{label, type}`. — [Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf); [Upload tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html)
- **Native Data Manager API (hostname = service key `url`):**
  - `GET/POST /data-manager/api/v3/datasetSchemas`
  - `GET/DELETE /data-manager/api/v3/datasetSchemas/{dataset_schema_id}`
  - `POST/GET /data-manager/api/v3/datasets`
  - `POST /data-manager/api/v3/datasets/{dataset_id}/data` (upload)
  - `GET/DELETE /data-manager/api/v3/datasets/{dataset_id}`
  - Docs: `/data-manager/api/v3/doc`, Swagger `/data-manager/doc/ui` — [Help PDF §10.2](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Native Model Manager API:**
  - `GET /model-manager/api/v3/modelTemplates`
  - `GET /model-manager/api/v3/businessBlueprints`
  - `GET/POST /model-manager/api/v3/jobs` (max 15 simultaneous PENDING/RUNNING)
  - `GET/DELETE /model-manager/api/v3/jobs/{job_id}`
  - `GET/DELETE /model-manager/api/v3/models/{model_name}`
  - `GET/POST /model-manager/api/v3/deployments`; `GET/DELETE .../deployments/{deployment_id}`
  - Docs/Swagger under `/model-manager/api/v3/doc` and `/model-manager/doc/ui` — [Help PDF §10.3](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Inference API:**
  - `POST /inference/api/v3/models/{model_name}/versions/1`
  - Spec: `/inference/api/v3/doc`; Swagger `/inference/doc/ui`
  - Body: `{ "topN": N, "objects": [ { "objectId": "...", "features": [ {"name","value"} ] } ] }`
  - Limits: request ≤ 200 KB; objects 1–50; features ≤ 60; feature value ≤ 1024 chars; `topN` optional (not mandatory); for regression `topN` must be 1. — [Help PDF §10.4 / Technical Constraints](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf); [Python SDK InferencePaths](https://data-attribute-recommendation-python-sdk.readthedocs.io/en/latest/api.html)
- **AI API path (recommended by SAP for advanced features):** file upload `PUT {{url}}/model-manager/v2/lm/files/{{folderName}}/{{datasetFile}}` with `Content-Type: application/octet-stream`; per-file ≤ 500 MB; merged dataset ≤ 5 GB and ≥ 10 records; scenarios/artifacts/configurations/executions/deployments under `/model-manager/v2/lm/...`; inference still uses native Inference API; enables batch inference, feature contribution scores, transfer learning, multi-label regression. — [Help PDF AI API Reference](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Workflow statuses:** dataset `NO_DATA` → `VALIDATING` → `SUCCEEDED`; job `PENDING` → `RUNNING` → `SUCCEEDED`; deployment `PENDING` → `SUCCEEDED`/`RUNNING` (AI API deployments report `RUNNING` + `deploymentUrl`). — Tutorials + [Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Example schema (Help sample):** features description/TEXT, manufacturer/CATEGORY, price/NUMBER; hierarchical labels F1_readable, F2_readable, F3_readable as CATEGORY. — [Help PDF §10.2](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- **Enterprise technical limits (Standard plan):** features ≤ 60; labels ≤ 30; modelName ≤ 56 chars; inference ≤ 200 KB / 50 objects. — [Help PDF §11](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Regression output shape: `value` + `std` (not probability); classification: predicted labels with probabilities; `topN` returns up to N candidates. — [Regression predict tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-swagger-regression-predict/); [IOR predict tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-swagger-ior-predict/)

### Inferences
- A replacement for DAR-style material recommendation must cover at least: **schema-defined tabular features**, **multi-attribute / hierarchical label prediction**, **confidence-ranked candidates (topN)**, **numeric regression**, and preferably **batch scoring**—whether via trained models (DAR style) or foundation-model in-context learning (RPT-1 style).

### Gaps
- Exact JSON response schema for classification inference (field names for probability arrays) not fully quoted in Help PDF OCR extract; SDK/tutorials confirm probability/`topN` behavior but a single canonical response example for hierarchical labels was not captured here.
- Base URL hostnames are region/instance-specific from service keys; no single global public endpoint string.

## How would DAR typically be applied to material master / SAP MM attribute filling?

### Takeaway
Typical MM/MDG pattern: train on historical material master rows (features = known descriptive/type fields; labels = missing/target attributes such as material group/class/hierarchy), deploy, then call inference during create/change (often via ISLM + MDG derivation BAdI) to fill attributes with confidence scores.

### Cited Findings
- Official use case: “Get suggestions of material class and its characteristics when creating new material requests.” — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation)
- Related official use cases: commodity code prediction for new products; resolve master data inconsistencies; price estimation from description—all map to MM attribute enrichment. — [What Is DAR](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation)
- Tutorial analogy: product master categorization/hierarchy automation from description + manufacturer + price → multi-level categories with confidence—same supervised fill pattern as MM. — [Upload Data tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html)
- Hierarchical model template explicitly recommended for “prediction of multiple classes that form a hierarchy (a product hierarchy, for example).” — [Help PDF Model Templates](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- SAP Community (Oct 2025) MDG + ISLM pattern:
  - Create DAR instance + service key on BTP.
  - In MDG/S/4, create side-by-side Intelligent Scenario type **Data Attribute Recommendation**.
  - CDS view example `Z_I_MATDAR` with **MATNR, MTART, MATKL**; train to predict **MATKL** from **MTART**.
  - Prediction class implements `IF_ISLM_INTS_SBS_DAR`.
  - Connection mapping via `ISLM_CONN_MAP` using DAR service key / OAuth profile.
  - Train & deploy in Intelligent Scenario Management; MDG derivation BAdI calls DAR during CR to derive material group. — [Manage AI DAR in SAP MDG using ISLM](https://community.sap.com/t5/technology-blog-posts-by-sap/manage-ai-dar-in-sap-mdg-using-intelligent-scenario-lifecycle-management/ba-p/14149028)
- Capabilities a material-number / material-master replacement must cover (derived from DAR feature set above):
  1. Ingest historical material master tabular data (CSV/CDS export) with mixed text/category/number columns.
  2. Define which MM fields are inputs vs predicted labels (single- or multi-label; hierarchical taxonomies).
  3. Train or otherwise learn mapping from incomplete descriptions/types to missing attributes.
  4. Return ranked predictions with confidence for interactive MDG/MM UI acceptance.
  5. Support numeric attribute prediction where needed (prices, measures).
  6. Integrate into create/change workflows (API or ISLM/BAdI equivalent).
  7. Optionally batch-score large master-data backfills.
  8. Operate within BTP/S/4 security (OAuth service keys / side-by-side AI connectivity). — synthesis of [Help use cases](https://help.sap.com/docs/data-attribute-recommendation/data-attribute-recommendation/what-is-data-attribute-recommendation), [MDG ISLM blog](https://community.sap.com/t5/technology-blog-posts-by-sap/manage-ai-dar-in-sap-mdg-using-intelligent-scenario-lifecycle-management/ba-p/14149028), [API constraints](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- Successor angle for same MM use cases: RPT-1 classification/regression on structured rows without training; provide labeled material examples + rows marked `[PREDICT]` for target attributes. — [RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/); [Community guidance](https://community.sap.com/t5/technology-q-a/sap-btp-deprecation-of-data-attribute-recommendation-for-btp-trial/qaq-p/14401645)

### Inferences
- DAR did **not** primarily “recommend the next material number (MATNR)”; it recommended **attributes of** materials. Material-number generation would be out of DAR’s core design unless framed as categorical prediction over a closed code set (unusual for MATNR).
- For Mygo-style “material recommendation / attribute filling,” the DAR capability baseline to replace is **attribute inference with confidence**, especially MATKL/class/hierarchy/commodity/price—not SKU retrieval ranking.
- Post-DAR builds should evaluate **SAP-RPT-1** first as SAP’s designated successor for classification/regression on tabular business data, then assess gaps (training persistence, ISLM DAR scenario type, hierarchical labels, batch jobs, MDG BAdI contracts).

### Gaps
- No official SAP Help “MM integration guide” beyond the high-level material-class use case bullet; ISLM/MDG steps are community-documented (SAP employee blog, Oct 2025) and may lag DAR eligibility removal.
- Unclear whether ISLM Intelligent Scenario type “Data Attribute Recommendation” remains creatable after Eligible Cloud Services removal.
- No quantified accuracy benchmarks for MM attribute prediction published in official Help.
- RPT-1 row/context limits and enterprise integration path for MDG derivation were not fully researched in this DAR-scoped note (covered only at successor-pointer level).
