# HANA Material Master + RPT-1 Application Architecture (DAR Replacement PoC)

## Which HANA/S/4 tables or APIs typically expose material master (MARA, MARC, MAKT, CDS views, OData Product Master APIs)?

### Takeaway
In ECC and on-prem S/4, classic material master tables still exist (`MARA` general, `MARC` plant, `MAKT` descriptions); in S/4HANA cloud-oriented development the stable contract is released CDS views (`I_Product`, `I_ProductPlant`, `I_ProductDescription`) and OData Product Master APIs (`API_PRODUCT_SRV` / private-edition equivalents), not direct table reads.

### Cited Findings
- Classic ECC/S/4 table mapping to released CDS views: `MARA` → `I_Product` (general product data); `MAKT` → `I_ProductDescription`; `MARM` → `I_ProductUnitsOfMeasure`; plant-related data historically in `MARC` is exposed via `I_ProductPlant` (documented as reading from compatibility/NSDM views such as `nsdm_e_marc`). — [abap.es table→CDS mapping](https://www.abap.es/en/tablas-cds/); [I_Product CDSee](https://cdsee.me/sap-s4hana-private-cloud/view/I_Product); [I_ProductPlant CDSee](https://cdsee.me/sap-s4hana-private-cloud/view/I_ProductPlant); [I_ProductDescription CDSee](https://cdsee.me/sap-s4hana-private-cloud/view/I_ProductDescription)
- `I_Product` is a Basic CDS Dimension reading from `mara`, exposing product number (`Product`), type, group, units, weights, status flags, and many associations; authorization objects include `M_MATE_MAN`, `M_MATE_MAR`, `M_MATE_WGR`. — [I_Product CDSee / Help excerpt](https://cdsee.me/sap-s4hana-private-cloud/view/I_Product)
- `I_ProductDescription` reads from `makt` with keys `Product`, `Language` and field `ProductDescription`. — [I_ProductDescription CDSee](https://cdsee.me/sap-s4hana-private-cloud/view/I_ProductDescription)
- In S/4HANA, material/product number length grows from 18 to 40 characters versus ECC; interfaces that assume fixed 18-char `MATNR` break. — [abap.es MARA note](https://www.abap.es/en/tablas-cds/); [API_PRODUCT_SRV entity notes](https://sapdevtools.com/tools/s4hana-api-browser/api_product_srv)
- Released CDS views (`I_…`) are the stable ABAP Cloud / S/4 contract; direct table access is discouraged because physical storage can change (e.g., stock no longer in `MARD` the same way; MATDOC-driven stock). — [abap.es guidance](https://www.abap.es/en/tablas-cds/)
- Official Product Master CDS surface continues to expand (examples: `I_ProductSCM`, `I_ProductHierarchy`, `I_ProductBrand`, `I_ProductConsumption`, `I_ProductWrhsMgmt`; `I_Product` field additions such as `SegmentationStructure` in 2025 FPS01). — [S/4HANA 2023 FPS03 What’s New](https://help.sap.com/doc/b870b6ebcd2e4b5890f16f4b06827064/2023.003/en-US/WN_OP2023_FPS03_EN.pdf); [S/4HANA 2025 What’s New](https://help.sap.com/doc/b870b6ebcd2e4b5890f16f4b06827064/2025.000/en-US/WN_OP2025_EN.pdf); [2025 FPS01 What’s New](https://help.sap.com/doc/b870b6ebcd2e4b5890f16f4b06827064/2025.001/en-US/WN_OP2025_FPS01_EN.pdf)
- OData Product Master (A2X) service `API_PRODUCT_SRV` exposes entity sets including `A_Product`, `A_ProductDescription`, `A_ProductPlant`, `A_ProductStorageLocation`, `A_ProductValuation`, `A_ProductSalesDelivery`, `A_ProductUnitsOfMeasure` for read/create/update. — [API_PRODUCT_SRV entity browser](https://sapdevtools.com/tools/s4hana-api-browser/api_product_srv); [Business Accelerator Hub Product API](https://api.sap.com/api/API_PRODUCT_SRV/overview)
- Public Cloud activation pattern: communication scenario `SAP_COM_0009` for `API_PRODUCT_SRV`; Private Edition activates OData V2 via `/IWFND/MAINT_SERVICE` (Hub links differ: Public `API_PRODUCT_SRV`, Private `OP_API_PRODUCT_SRV_0001`). — [API consumption Public vs Private](https://community.sap.com/t5/technology-blog-posts-by-members/api-consumption-s-4-hana-cloud-public-edition-and-s-4-hana-cloud-private/ba-p/14162598)
- Example read pattern for ML feature extraction: `GET .../A_Product?$filter=ProductType eq 'FERT'&$select=Product,ProductType,ProductGroup,BaseUnit&$expand=to_Description&$top=10`. — [API_PRODUCT_SRV examples](https://sapdevtools.com/tools/s4hana-api-browser/api_product_srv)
- RAP/EML product creation demos build unmanaged BOs on `I_Product`, `I_ProductDescription`, `I_ProductPlant` rather than classic `BAPI_MATERIAL_SAVEDATA` for cloud-aligned write paths. — [RAP/EML material creation community post](https://community.sap.com/t5/technology-blog-posts-by-members/creating-material-master-data-in-sap-s-4hana-using-rap-and-eml/ba-p/14300852)
- Custom fields for Product can be enabled on both `API_PRODUCT_SRV` and `I_Product` via Custom Fields business context “Master Data: Product General”. — [Product Web Ordering & Reporting PDF](https://help.sap.com/doc/3239e4a321d04e8590e46f5a07044737/SHIP/en-US/Product_Web_Ordering_and_Reporting.pdf)

### Inferences
- For a BTP side-by-side PoC reading material attributes, prefer **OData Product Master** (or a thin CAP remote service wrapping it) over raw SQL on `MARA`/`MARC`/`MAKT`, unless the PoC only has HANA sidecar tables / replicated extracts.
- Feature columns for RPT-1 attribute prediction typically come from general data (`ProductType`, `ProductGroup`, `BaseUnit`, industry sector, weights) + description text as a categorical/feature column + optional plant fields (`Plant`, procurement type, MRP type)—not from collaborative interaction logs.
- “Recommend a material number” as a **classification target** over the full `MATNR` catalogue is often a poor fit for RPT-1 class-count guidance (256 / ~1024 classes recommended); better formulations predict **attributes** or retrieve **similar products**.

### Gaps
- No single official Help page was successfully fetched listing every Product Master CDS view end-to-end in one place (Hub/CDSee/What’s New fragments used instead).
- Exact ECC-only vs S/4-only physical layout for every MM table variant (e.g., classification `AUSP`/`CABN`, sales `MVKE`) was not exhaustively inventoried here.
- Sandbox TryOut on Accelerator Hub is Public Cloud–oriented; Private Edition often lacks Hub sandbox due to Cloud Connector / private network. — [API consumption post](https://community.sap.com/t5/technology-blog-posts-by-members/api-consumption-s-4-hana-cloud-public-edition-and-s-4-hana-cloud-private/ba-p/14162598)


## How do BTP apps commonly connect to HANA Cloud / on-prem HDB for read access (destinations, CAP, Cloud Connector)?

### Takeaway
Confirmed pattern split: **HANA Cloud** is usually bound directly as CAP persistence (HDI / service binding); **on-prem HANA or S/4** is reached via **Destination + Connectivity + Cloud Connector** as HTTP/OData (or exposed XS/CAP OData), not as a native CAP database for a Cloud Foundry CAP app.

### Cited Findings
- CAP production on Cloud Foundry uses `cds add hana` with an SAP HANA Cloud database and `hdi-shared` entitlement; local SQLite is a stand-in only. — [CAP Deploy to Cloud Foundry](https://cap.cloud.sap/docs/guides/deploy/to-cf)
- CAP remote OData consumption uses BTP Destinations; with SAP Cloud SDK HTTP client, full Destination features including **on-premise** connectivity are supported; native fetch client currently supports Internet + limited auth types. — [CAP Node.js Remote Services](https://cap.cloud.sap/docs/node.js/remote-services); [CAP Deploy CF remote services](https://cap.cloud.sap/docs/guides/deploy/to-cf)
- Typical CAP destination config for S/4 OData: remote service `kind: odata` / `odata-v2` with `credentials.destination` naming a Destination that points at `/sap/opu/odata/sap/...`. — [CAP Consuming Services (archived guide)](https://cap.cloud.sap/docs/guides/services/consuming-services); [CAP Java Remote Services](https://cap.cloud.sap/docs/java/cqn-services/remote-services)
- Cloud Connector is required for cloud-to-on-premise: expose internal host/port, map virtual host, create Destination with `ProxyType=OnPremise`; CAP then routes via Destination + Connectivity services (`cds add destination,connectivity,xsuaa`). — [SAP Community CAP local ↔ on-prem](https://community.sap.com/t5/technology-blog-posts-by-sap/establishing-connectivity-between-a-local-cap-runtime-and-on-premise/ba-p/14219908); [CodeGoLive CAP Cloud Connector notes](https://www.codegolive.com/topics/cap-58-connectivity)
- Confirmed community consensus: a CF CAP app **cannot** simply register on-prem HANA as its primary DB via Cloud Connector; options are (1) expose OData/SQL HTTP from on-prem and consume via Destination, or (2) run CAP on HANA XSA on-prem. — [BTP CAP → HANA on-prem Q&A](https://community.sap.com/t5/technology-q-a/btp-cap-application-connected-to-hana-on-premise-through-cloud-connector/qaq-p/12460258)
- SAP Cloud SDK resolves destinations; if `ProxyType` is `OnPremise`, traffic goes through Cloud Connector. — [SAP Cloud SDK On-Premise Connectivity](https://sap.github.io/cloud-sdk/docs/js/features/connectivity/on-premise)
- Connectivity Service documentation distinguishes cloud-to-on-premise (Cloud Connector tunnel) vs on-premise-to-cloud (service channels, e.g., local tools to HANA Cloud). — [Connectivity on SAP Platform PDF](https://help.sap.com/doc/92c0b171cceb4db2a93518b34b84febd/Cloud/en-US/connectivity_service.pdf)

### Inferences
- **PoC path A (simplest):** CSV or OData extract of Product Master → store/feature-engineer in HANA Cloud (trial) → call RPT-1. No Cloud Connector needed.
- **PoC path B (live S/4):** CAP remote service → Destination → (Cloud Connector if private) → `API_PRODUCT_SRV`; assemble tabular context in CAP; call AI Core deployment.
- **PoC path C (raw HDB SQL):** only realistic if data already lives in HANA Cloud / replicated tables under your control; treating ECC/S/4 application tables as a remote SQL DB from BTP CAP is non-standard and poorly supported.

### Gaps
- Official step-by-step for “CAP SQL to on-prem HANA via Cloud Connector TCP/service channel” remains sparse; most SAP guidance pushes OData/HTTP.
- Integration Suite as a material-data pipe for this PoC was not deeply validated beyond trial availability notes (see trial section).


## What does a practical end-to-end flow look like: incomplete material record → HDB features → RPT-1 → recommended attributes / material?

### Takeaway
Confirmed SAP pattern for RPT-1 is **tabular in-context learning**: send context rows (complete historical materials) + query rows with `[PREDICT]` placeholders for missing attribute columns; no training job. DAR is explicitly being sunset with SAP-RPT-1 named as the alternative for attribute-style prediction.

### Cited Findings
- DAR Help states the service was **removed from Eligible Cloud Services on March 31, 2026**, remains available only until end of current subscription, and directs customers to **SAP-RPT-1 from SAP AI Core** as an alternative. DAR use cases explicitly include material class/characteristics, commodity codes, master-data inconsistencies, price estimation from description. — [DAR Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- DAR community scenarios: recommend categories/subcategories and material classes/characteristics during material master creation/stewardship. — [DAR master data community blog](https://community.sap.com/t5/technology-blog-posts-by-sap/make-efficient-and-high-quality-master-data-management-a-reality-with-data/ba-p/13451722); [DAR upload tutorial](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html)
- MDG + DAR via ISLM: CDS training view with inputs (e.g., `MTART`) and targets (e.g., `MATKL`); MDG derivation BAdI calls DAR to fill attributes in change requests. — [MDG DAR ISLM blog](https://community.sap.com/t5/technology-blog-posts-by-sap/manage-ai-dar-in-sap-mdg-using-intelligent-scenario-lifecycle-management/ba-p/14149028)
- SAP-RPT-1 is a table-native relational foundation model: classification + regression via in-context learning; no fine-tuning; context examples + `[PREDICT]` markers; models `sap-rpt-1-small` / `sap-rpt-1-large`. — [SAP-RPT-1 Help (GitHub SAP-docs)](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md); [RPT-1 developer tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Specs (Help): small — max 2048 context rows, 100 columns, ~256 target classes recommended, recommended context 500–2000; large — max 65536 rows, 256 columns, ~1024 classes, recommended 4000–8000; both allow ≤128 prediction rows and ≤10 target columns per request. Access via `foundation-models` / executable `aicore-sap`. — [SAP-RPT-1 Help](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- Tutorial adds: ephemeral processing (data never stored / not used to modify weights); missing-data resilience; semantic column names improve accuracy; requires **AI Core extended plan** for Gen AI Hub access; predict URL pattern `.../v2/inference/deployments/{id}/predict`. — [RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Architecture Center golden path: (1) formulate structured prediction + extract S/4 tables, (2) deploy SAP-RPT on AI Core, (3) evaluate with context/holdout split, (4) for production use **Tabular AI Orchestration** (auto context selection; data sources include HANA Data Lake Files and S3). Direct `/predict` for evaluation/custom pipelines. — [Predictive & Tabular AI with SAP-RPT-1](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai)
- Explainability (sap-rpt-1.5+): column scores + influential context rows—signals, not causal proof. — [Architecture Center RPT page](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai)

### Confirmed PoC end-to-end flow (attribute fill / DAR replacement)
1. **Source:** Pull product rows from `API_PRODUCT_SRV` / CDS (`Product`, `ProductType`, `ProductGroup`, `BaseUnit`, description, plant attrs) into CAP or a staging table/CSV in HANA Cloud / object store.
2. **Label known targets:** Choose missing-attribute targets analogous to DAR (e.g., `ProductGroup`/`MATKL`, material class, commodity code, industry-specific custom fields)—**not** user–item collaborative scores.
3. **Assemble RPT payload:** N context rows with filled targets + 1…128 query rows with `[PREDICT]` on target columns; keep column names business-meaningful.
4. **Infer:** CAP/service calls AI Core deployment `/predict` (or Tabular AI Orchestration in a fuller setup).
5. **Return:** Predicted attributes + confidence; optionally show explainability column/row scores; write-back only via governed MDG/API update (not silent overwrite).

### Speculative but realistic extension (material-number suggestion)
- **Not confirmed as an SAP reference architecture** for RPT-1: treating full `Product` ID as classification target when catalogue cardinality >> ~1k classes.
- Practical hybrid (speculative design): (a) vector/semantic retrieval to shortlist similar materials from description + key attributes, then (b) RPT-1 to predict missing attributes **or** rank among a small candidate set encoded as a low-cardinality class column.

### Inferences
- The “recommendation engine” name is misleading: this PoC is **DAR-style attribute recommendation / tabular prediction**, not collaborative filtering (no user–item matrix, no ALS/implicit feedback).
- Closest SAP-documented productionization path today is **CAP/app → AI Core RPT-1** (eval) then **Tabular AI Orchestration** for context management—not a classic MLOps train/deploy cycle like DAR’s Model Manager.

### Gaps
- No official SAP sample was found that wires **live `API_PRODUCT_SRV` → RPT-1** for material attributes end-to-end; material+DAR samples and RPT-1 payment/TLT samples exist separately.
- Tabular AI Orchestration’s exact connector support for live S/4 OData (vs HANA Data Lake Files / S3) was not fully documented in the fetched Architecture Center page.


## Is the use case closer to (a) missing attribute prediction, (b) similar-material retrieval, or (c) both — and how would each be implemented with RPT-1 vs vector search?

### Takeaway
**DAR replacement = (a) missing attribute prediction**, which maps directly to RPT-1 classification/regression. **Similar-material / “recommend material number” = (b)** maps to embeddings + HANA Vector Engine (or RAG), not to RPT-1’s core API. Most real master-data stewards need **(c) both** as a composed app.

### Cited Findings
- DAR is defined as classifying entities and predicting missing numerical/categorical attributes from free text, numbers, and categories—master-data stewardship, not collaborative filtering. — [DAR Help PDF](https://help.sap.com/doc/9acd3659da9243e1920152764ccb585b/SHIP/en-US/c61a702f50e0450dbc438b81c409a4b7.pdf)
- RPT-1: tabular classification/regression only; “exclusively for tabular data — does not process text, images, or audio” as a generative modality; max 128 prediction rows; class-count guidance ~256/1023. — [RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/); [SAP-RPT-1 Help](https://raw.githubusercontent.com/SAP-docs/sap-artificial-intelligence/main/docs/sap-ai-core/generativeAI/sap-rpt-1-f128f5e.md)
- Semantic search / similar-item pattern on BTP: CAP + embedding model via GenAI Hub + store vectors in **HANA Cloud Vector Engine** + cosine similarity; CAP LLM Plugin samples document destination to AI Core (`OAuth2ClientCredentials`, `URL.headers.AI-Resource-Group`). — [Architecture Center semantic search RA](https://raw.githubusercontent.com/SAP/architecture-center/main/docs/ref-arch/RA0005/2-semantic-search/readme.md); [CAP vector engine sample architecture](https://github.com/SAP-samples/cap-ai-vector-engine-sample/blob/main/documentation/architecture.md); [RAG CAP community blog](https://community.sap.com/t5/technology-blog-posts-by-sap/rag-with-sap-hana-cloud-vector-engine-genai-hub-amp-cap/ba-p/13700459)
- Product-master RAG sample exists: CAP LLM Plugin app uploads S/4 product CSV, creates embeddings, answers natural-language product questions / retrieves relevant products. — [AjitKP91/cpa-rag-usecase](https://github.com/AjitKP91/cpa-rag-usecase)
- Official CAP GenAI RAG samples: [SAP-samples/cap-ai-vector-engine-sample](https://github.com/SAP-samples/cap-ai-vector-engine-sample), [SAP-samples/btp-cap-genai-rag](https://github.com/SAP-samples/btp-cap-genai-rag), [btp-cap-genai-semantic-search](https://github.com/SAP-samples/btp-cap-genai-semantic-search).

### Implementation mapping (confirmed tech vs speculative composition)

| Goal | Fit | Implementation |
| --- | --- | --- |
| (a) Fill `ProductGroup`, class, commodity code, custom attrs | **Confirmed RPT-1** | Context materials with known attrs; query incomplete row with `[PREDICT]` |
| (b) “Find similar materials / suggest existing material number” | **Confirmed vector/RAG**, not RPT-1 | Embed description (+ attrs); `COSINE_SIMILARITY` top-k; optional LLM summarize |
| (c) Steward UX combining both | **Speculative composition** | Retrieve top-k similars → optionally constrain RPT targets / show neighbors as explanations |
| Classic collaborative filtering (users who bought X…) | **Out of scope** | Different data (transactions/interactions); neither DAR nor RPT-1 is designed for this |

### Inferences
- Naming collision risk: “Recommendation Engine” in retail CF sense ≠ DAR/RPT-1 attribute suggestion.
- If stakeholders insist on “recommend material number,” lead with **vector retrieval** PoC; use RPT-1 for **attribute completion** on create/extend flows.

### Gaps
- No SAP-published benchmark comparing RPT-1 vs embeddings for material-number suggestion accuracy.
- Whether RPT-1 treats long free-text descriptions as ordinary categorical/string columns sufficiently for MM description-driven classification (Help emphasizes tabular structure; tutorial says it does not process “text” as a modality)—treat description as a feature column but validate empirically.


## What sample apps, CAP projects, or SAP tutorials exist for material master + AI on BTP?

### Takeaway
There are strong samples for **(material/product data + RAG/vector)** and strong samples for **(RPT-1 tabular prediction)**, plus historical **DAR + master data / MDG** tutorials—but **no first-party end-to-end “Product Master OData → RPT-1” sample** was found.

### Cited Findings
- RPT-1 usage tutorial (deploy, Launchpad, Python `sap-ai-sdk-gen`, JS `@sap-ai-sdk/rpt`, Bruno); Bruno samples under [SAP-samples/aicore-genai-samples](https://github.com/SAP-samples/aicore-genai-samples/tree/main/genai-sample-apps). — [RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Architecture Center: Predictive & Tabular AI with SAP-RPT-1 (TLT example; Tabular AI Orchestration). — [Architecture Center](https://architecture.learning.sap.com/docs/golden-path/ai-golden-path/build-and-deliver/predictive-tabular-ai)
- Access patterns / BP notes: [btp-ai-bp SAP RPT](https://btp-ai-bp.docs.sap.com/docs/technical-view/ai-services/sap-rpt); product page [SAP-RPT](https://www.sap.com/products/artificial-intelligence/sap-rpt.html)
- Product master RAG CAP sample (community): [cpa-rag-usecase](https://github.com/AjitKP91/cpa-rag-usecase)
- Official CAP + Vector Engine / GenAI Hub samples: [cap-ai-vector-engine-sample](https://github.com/SAP-samples/cap-ai-vector-engine-sample); [btp-cap-genai-rag](https://github.com/SAP-samples/btp-cap-genai-rag); learning journey Generative AI CAP development with product catalog CSV. — [learning.sap.com GenAI CAP](https://learning.sap.com/courses/prd-hc-introduction/generative-ai-cap-development_ec1c00d9-26e4-4720-b0fc-a52d18c83786); [HANA Cloud intelligent CAP blog](https://community.sap.com/t5/technology-blog-posts-by-sap/sap-hana-cloud-intelligent-application-cap-application-with-vector-engine/ba-p/14394246)
- DAR tutorials still useful historically for dataset shape: [Upload Data to DAR](https://developers.sap.com/tutorials/cp-aibus-dar-upload-data.html); MDG ISLM wiring: [MDG DAR blog](https://community.sap.com/t5/technology-blog-posts-by-sap/manage-ai-dar-in-sap-mdg-using-intelligent-scenario-lifecycle-management/ba-p/14149028)
- Product Master API discovery: [api.sap.com API_PRODUCT_SRV](https://api.sap.com/api/API_PRODUCT_SRV/overview); Private Edition sibling [OP_API_PRODUCT_SRV_0001](https://api.sap.com/api/OP_API_PRODUCT_SRV_0001/overview)

### Inferences
- Fastest PoC scaffolding: clone RPT Bruno/Python sample + feed a Product Master CSV shaped like DAR training data (`ProductType` → `ProductGroup`, etc.).
- Parallel PoC for “find material”: clone CAP vector/RAG sample and swap in product descriptions from `A_ProductDescription`.

### Gaps
- First-party CAP project that calls RPT-1 from Node/Java CAP handlers (vs Python SDK / Bruno) was not located in this pass.
- CAP LLM Plugin noted as beta / not production-ready in older sample docs—verify current support status before production reliance. — [RAG CAP blog](https://community.sap.com/t5/technology-blog-posts-by-sap/rag-with-sap-hana-cloud-vector-engine-genai-hub-amp-cap/ba-p/13700459)


## Trial account constraints: HANA Cloud trial, Integration Suite, AI Core / GenAI Hub availability?

### Takeaway
**HANA Cloud free tier works in BTP trial** (with nightly stop / size limits). **GenAI Hub / RPT-1 needs AI Core extended plan**, which is **not reliably available on classic BTP Trial entitlements**; community reports AI Core missing from trial even when labeled free-tier elsewhere. Prefer **PAYG/enterprise + free tier where offered**, or the separate **30-day AI Core basic trial** (status has been offline).

### Cited Findings
- HANA Cloud free tier available in BTP trial **and** productive free-tier accounts; free-tier size **16 GB / 1 vCPU / 80 GB**; instances **stopped nightly** and must be restarted; deleted if not restarted within 30 days; JSON document store / larger features not in free tier. Trial extends with activity up to 90 days. — [HANA Cloud free tier tutorial](https://developers.sap.com/tutorials/hana-cloud-mission-trial-1/)
- Generative AI Hub available **only with AI Core extended plan**; free AI Core plan discontinued (announcement: discontinued 2026-05-22 per Help); alternative 30-day free trial including GenAI Hub referenced. — [SAP AI Core Help PDF](https://help.sap.com/doc/c31b38b32a5d4e07a4488cb0f8bb55d9/CLOUD/en-US/f17fa8568d0448c685f2a0301061a6ee.pdf); [GenAI Hub provisioning tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-provisioning)
- Community accepted answer (Apr 2026): AI Core (despite “Free Tier” labeling in learning content) **not assignable in BTP Trial**—requires non-trial account. — [AI Core trial entitlement Q&A](https://community.sap.com/t5/technology-q-a/unable-to-assign-sap-ai-core-service-in-btp-trial-for-generative-ai-hub/qaq-p/14368379)
- SAP AI Core product trial page: 30-day basic trial includes Launchpad/GenAI Hub; **“trial environment is temporarily offline”** at time of fetch. — [AI Core trial page](https://www.sap.com/products/artificial-intelligence/core-ai-trial.html)
- RPT-1 tutorial prerequisites explicitly require commercial BTP or Advanced Trial paths and **extended** AI Core plan. — [RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Integration Suite: free-tier option for BTPEA/PAYG (1 concurrent free instance per global account, 90-day limit per instance, all regions except Mainland China per Mar 2025 overview); separate 30-day shared basic trial page also reported offline; BTP Trial Integration Suite historically limited to specific regions (US East AWS, Singapore Azure). — [Integration Suite 2025 overview PDF](https://assets.dm.ux.sap.com/sap-user-groups/pdfs/250318_sap_integration_suite_2025.pdf); [Integration Suite trial page](https://www.sap.com/products/technology-platform/integration-suite/trial.html); [Integration Suite trial setup blog](https://community.sap.com/t5/technology-blog-posts-by-members/step-by-step-guide-to-create-sap-integration-suite-trial-account-and/ba-p/14297037)
- Vector Engine on HANA Cloud: samples state QRC 1/2024+; Vector Engine automatically enabled (no manual activation) in newer setups—but **HANA free-tier size may constrain advanced engines**; validate whether Vector Engine works on 16 GB free-tier before promising that path. — [btp-cap-genai-semantic-search setup](https://github.com/SAP-samples/btp-cap-genai-semantic-search/blob/main/docs/tutorial/2-Setup%20and%20Deploy.md); [HANA free tier limits](https://developers.sap.com/tutorials/hana-cloud-mission-trial-1/)

### Trial-friendly prototype paths (actionable)
1. **Minimum viable RPT attribute PoC:** PAYG/enterprise subaccount with AI Core **extended** (or restored 30-day AI Core trial) + local/CSV Product Master extract + Bruno/Python RPT sample. Skip live S/4 and Integration Suite initially.
2. **HANA staging PoC:** BTP Trial HANA Cloud free tier to store extracted material features; still need non-trial AI Core for RPT-1 inference.
3. **Live S/4 read PoC:** Destination (+ Cloud Connector if private) to `API_PRODUCT_SRV`; Integration Suite only if you already need iFlows—**not required** for CAP→Destination→OData.
4. **Similar-material PoC:** CAP vector sample + GenAI Hub embeddings—same AI Core extended dependency; HANA Vector Engine may need non-free-tier HANA if free tier blocks it (verify).

### Gaps
- Exact current entitlement matrix for “Advanced Trial” vs classic trial vs PAYG free-tier for AI Core extended changes frequently; always re-check Discovery Center before committing a PoC plan.
- Confirmed Vector Engine availability on HANA Cloud **free tier 16 GB** was not proven in primary Help during this research.


## Security, data residency, and master-data governance considerations for material data leaving HDB to an AI service?

### Takeaway
SAP positions RPT-1 inference as **ephemeral, non-training, SAP-hosted** tabular inference with regional AI Core residency options—generally a stronger control story than sending master data to arbitrary external LLMs—but **governance still requires human/MDG write-back, least-privilege extraction, and careful observability settings** because payloads can contain commercially sensitive product design data.

### Cited Findings
- RPT-1 security posture (SAP Community architecture post by SAP): structured JSON not free-text prompts → classic prompt injection largely N/A; no weight updates / no memorization across requests; **ephemeral in-memory inference**; SAP-managed model (data stays in SAP control boundary vs partner LLM path); confidence-scored bounded outputs. — [Secure Data Flow RPT-1 vs LLM orchestration](https://community.sap.com/t5/technology-blog-posts-by-sap/secure-data-flow-for-ai-inference-on-sap-btp-rpt-1-vs-llm-orchestration/ba-p/14323578)
- Tutorial: “Ephemeral data processing — Data is never stored or used to modify model weights.” — [RPT-1 tutorial](https://developers.sap.com/tutorials/ai-core-genaihub-sap-rpt-model-usage/)
- Sovereign AI / residency: SAP AI Core deployed in SAP-operated regional data centers (Europe, North America, etc.) to keep AI data/prompts/execution in-region. — [SAP Sovereign AI](https://www.sap.com/products/security-and-sovereignty/sovereign-ai.html)
- Trust messaging: external model providers contractually restricted from training on customer data; tenant isolation for AI Core resources. — [Addressing AI Trust and Security](https://learning.sap.com/courses/positioning-ai-in-the-autonomous-enterprise-1/addressing-ai-trust-and-security-questions_aa1788bd-b602-440a-96ae-03264f6d9f10)
- Inference Observability: full request/response persistence is **opt-in** via headers; full payloads go to customer-registered **S3** without masking—customer responsibility for PII/consent; metadata-only mode available without object store. — [Inference Observability docs](https://github.com/SAP-docs/sap-artificial-intelligence/blob/main/docs/sap-ai-core/generativeAI/inference-observability-8e9dacc.md)
- Application-layer controls still required: XSUAA scopes, CAP `@requires`, audit correlation of user identity even when service-to-service OAuth calls AI Core. — [Secure Data Flow post](https://community.sap.com/t5/technology-blog-posts-by-sap/secure-data-flow-for-ai-inference-on-sap-btp-rpt-1-vs-llm-orchestration/ba-p/14323578)
- MDG pattern for DAR: predictions enter via derivation in change requests—human governance gate—not direct table update. — [MDG DAR ISLM blog](https://community.sap.com/t5/technology-blog-posts-by-sap/manage-ai-dar-in-sap-mdg-using-intelligent-scenario-lifecycle-management/ba-p/14149028)
- Product Master API / CDS authorization objects (`M_MATE_*`) still apply to extractions; least-privilege communication users for `SAP_COM_0009`. — [I_Product auth objects](https://cdsee.me/sap-s4hana-private-cloud/view/I_Product); [API activation patterns](https://community.sap.com/t5/technology-blog-posts-by-members/api-consumption-s-4-hana-cloud-public-edition-and-s-4-hana-cloud-private/ba-p/14162598)

### Inferences
- Prefer **RPT-1 path** over partner LLM orchestration when the payload is dense material master attributes (fewer prompt-injection and third-party training concerns).
- For PoC: disable full inference observability or use scrubbed/synthetic materials; for production: align AI Core region with HANA/S/4 residency; route write-backs through MDG or approved Product API with steward approval + confidence thresholds.
- Context-row selection matters for data minimization: do not ship the entire material catalogue if a stratified sample or Tabular AI Orchestration selection suffices.

### Gaps
- No customer-facing DPA excerpt was fetched spelling contractual residency guarantees per hyperscaler region for RPT-1 specifically (marketing/architecture claims only).
- Classification of material master as personal data vs commercial confidential data is customer-specific (usually commercial; may include supplier or batch-related personal data in extensions).


## Confirmed SAP patterns vs speculative designs (summary for report writer)

### Confirmed
- Material master exposure via `MARA`/`MARC`/`MAKT` (ECC/compat) and released CDS `I_Product*` + OData `API_PRODUCT_SRV`.
- BTP CAP → HANA Cloud binding for app DB; CAP → Destination/Cloud Connector for on-prem S/4 OData reads.
- DAR sunset messaging with **SAP-RPT-1 as named alternative** for attribute prediction.
- RPT-1 in-context tabular classification/regression via AI Core / GenAI Hub (`extended` plan).
- Vector Engine + embeddings for semantic product retrieval / RAG.
- Ephemeral RPT inference + regional AI Core positioning; opt-in observability persistence.

### Speculative (useful for PoC, not marketed as SAP reference)
- Composite “suggest material number” = vector shortlist + RPT attribute fill.
- Using RPT-1 to classify among thousands of `MATNR` values as a single target column.
- Tabular AI Orchestration directly on live S/4 without an extract/lake landing zone.
- Relying solely on BTP Trial entitlements for a full HANA + RPT-1 + Integration Suite stack.

### Terminology caution
- **DAR / RPT-1 attribute recommendation** ≠ **collaborative-filtering recommendation engine**. Keep these separated in architecture docs and stakeholder communications.
