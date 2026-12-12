# Data Sources, Storage, Processing, and Use

**Document Version:** 0.1 Draft
**Project:** `[PROJECT NAME]`
**Original Author and Licensor:** `[FULL LEGAL NAME]`

---

## 1. Purpose

This document describes:

* the external data sources used by the Software;
* the legal and intellectual-property principles applicable to those sources;
* how retrieved information is stored;
* why local caching is used;
* how retrieved information may be processed;
* how financial-statement data is used by the statistical models;
* the limitations of extracted and processed information;
* restrictions applicable to publication and commercial exploitation;
* responsibilities of users when interpreting Software outputs.

This document must be read together with the applicable versions of the documents on the folder `legal`.

No provision of this document grants rights in third-party data that the Project does not itself legally control.

---

# 2. Current Data Sources

The Software currently contains integrations intended to obtain information from:

### 2.1 SEC / EDGAR

The U.S. Securities and Exchange Commission's EDGAR system is used as the primary source of publicly filed company financial information.

The Software may retrieve information including financial-statement facts and filing metadata from publicly available company filings.

The SEC states that government-created SEC content and EDGAR public filing content are free to access and reuse.

---

### 2.2 FRED

The Software currently contains an integration with the Federal Reserve Bank of St. Louis FRED service for macroeconomic information.

FRED is an aggregator containing economic series originating from many different institutions and data owners.

The existence of a series in FRED does not mean that the Federal Reserve Bank of St. Louis owns the underlying economic observation or that every FRED series has the same permitted uses.

FRED series may be subject to rights belonging to the Federal Reserve Bank of St. Louis, another public institution, or a third-party provider.

---

# 3. Data Rights and Factual Information

The Project does not claim ownership of financial-statement facts, macroeconomic observations, or other factual information merely because the Software retrieves, stores, normalizes, or analyzes them.

The Project also does not assume that every factual value is itself capable of being owned through copyright.

Under applicable U.S. copyright principles, facts themselves are generally not protected by copyright, although copyright or other legal rights may apply to the manner in which information is selected, arranged, expressed, compiled, distributed, or accessed.

Accordingly, this Project distinguishes between:

1. the factual observation;
2. the source that originally produced or reported the observation;
3. the database or service through which the observation was obtained;
4. the contractual or intellectual-property rights applicable to that database or service;
5. the Software's own processing of the observation.

---

# 4. Source Attribution

Where a company reports a financial value in a financial statement, the company is treated by the Software as the **original reporting source** of that financial fact.

Where a government agency, central bank, statistical institution, or other organization calculates and publishes a macroeconomic indicator, that institution is treated as the **original producing or reporting source** of the observation.

This identification of a source does not necessarily mean that the factual value itself is subject to exclusive copyright ownership.

Where a separate agreement assigns rights in a dataset, database, compilation, or information service to another institution, the applicable contractual and intellectual-property arrangement must be respected.

The Software must therefore preserve, where reasonably possible, information identifying both:

* the original data source; and
* the provider through which the Software retrieved the information.

---

# 5. No Transfer of Third-Party Rights

Retrieving information through the Software does not transfer intellectual-property or contractual rights from the source or data provider to:

* the Original Author and Licensor;
* a Contributor;
* the Software user;
* the owner of the computer on which the data is stored.

Likewise, storing a copy of information on a user's computer does not, by itself, cause the user to acquire ownership of rights belonging to another person or institution.

Physical possession of a locally stored copy and legal ownership of intellectual property are different concepts.

---

# 6. Local Data Architecture

The Software is designed to use a local data-storage layer for data sources whose terms permit such storage.

The reference implementation uses a local SQLite database for approved cached information.

The local database is generated on the user's machine.

The Project does not operate a centralized database containing copies of every user's retrieved company information.

---

# 7. Purpose of Local Caching

Local storage is used primarily to avoid unnecessary repeated API requests.

A user may, for example:

1. retrieve a company's financial statements;
2. request a financial-risk analysis;
3. later compare the same company with another company;
4. later request another analytical report using the same financial statements.

Without local caching, each operation could unnecessarily request the same source data again.

Where permitted by the applicable provider, the Software therefore follows the architecture:

```text
External Provider
        ↓
retrieve source information
        ↓
normalize and validate
        ↓
approved local SQLite cache
        ↓
reuse for subsequent analyses
```

This architecture improves performance and reduces unnecessary load on external APIs.

For SEC/EDGAR content, efficient retrieval is consistent with the SEC's request that automated users retrieve only what they need and moderate requests to preserve fair access.

---

# 8. Local Storage Does Not Create Ownership

The user controls the physical device on which the local database exists.

That fact does not give the user ownership of intellectual-property or contractual rights applicable to source information contained in the database.

Similarly, the Original Author and Licensor does not claim ownership of third-party information merely because the Software created the database structure containing it.

The database implementation and schema may form part of the Software.

The source information stored within it remains subject to the legal status applicable to that information.

The Original Author and Licenssor discourage the usage of the data stored on the database outside the Software, since the usage of the data may be restricted to certain use cases.

---

# 9. Integrity of Cached Source Data

The local cache is intended to preserve a normalized representation of information retrieved from approved external sources.

Users must not intentionally alter cached source values and subsequently present those modified values as information retrieved from the original provider.

Direct manipulation of cached source records is not part of the supported analytical workflow.

If a user wishes to supply:

* corrected information;
* alternative information;
* proprietary information;
* simulated information;
* manually entered information;

that information should be introduced through an appropriate Software interface and clearly identified according to its actual source.

The purpose of this restriction is to preserve provenance and prevent manually altered information from being confused with information obtained from an external provider.

In case a user changes any values retrieved by the Software the responsability of any derived implications and interpretations are held by that user.

The Software must store the data retrived from the providers as-is from the data extractor. Any processing on the data must be made on runtime, preserving the original condition of the data and making it possible to aquire the same results by running the same queries.

Since the Software is designed to retrieve the information once and cach it any updates made on the data providers will not be reflected on the Software.

---

# 10. SEC Local Storage

The Project permits its reference implementation to locally cache information retrieved from SEC/EDGAR public filings.

The SEC expressly states that its government-created content and EDGAR public filing content are free to access and reuse.

SEC-derived cached information may therefore be used by the Software for the non-commercial analytical purposes permitted by the Project license, subject to:

* applicable fair-access requirements;
* proper source identification;
* Project use restrictions;
* applicable mandatory law.

The Project should retain sufficient provenance information to permit a retrieved value to be traced to its source where reasonably practical.

---

# 11. FRED Local Storage Restriction

FRED does not permit its users to store its data, therefore a new data request will be made in all report requests that may need it.

---

# 12. Data and Generative AI

Selected financial or economic information may be supplied to a user-selected generative-AI model for explanatory purposes. The Projects guidelines states that when possible all metrics, rates or scores must be calculated deterministicaly and the usage of LLMs is restricted to writing the report. Interpretation of numbers by the LLM must be required from the LLM on the generation of reports, but suficiente information to interpret the numbers must be provided on the prompt.

The Project does **not** use the supplied financial information to train or fine-tune the selected language model.

The Project does use retrived financial information to train statistical and ML models.

The intended architecture is:

```text
approved source data
        ↓
deterministic calculations
        ↓
financial metrics and scores
        ↓
selected analytical context
        ↓
language-model inference
        ↓
natural-language explanation
```

The language model is used to organize and explain analytical information.

It is not intended to calculate the Project's deterministic financial-risk scores.

---

# 13. Model Provider Terms Remain Applicable

The fact that this Project does not intentionally train a language model using retrieved information does not guarantee that every third-party model provider treats submitted information identically.

Users must comply with the terms applicable to their selected model and deployment method.

Where a remote model provider is used, the user must consider whether submitted information is:

* transmitted outside the user's machine;
* retained;
* logged;
* used for provider improvement;
* subject to another processing policy.

Local models may avoid some forms of external transmission but remain subject to their applicable model licenses.

After testing a model Contributors are encoraged to document its usage, pros and cons into the `MODEL_PROVIDERS.md` file.

---

# 14. Financial-Statement Data Used for Statistical Modeling

Financial-statement information obtained from approved sources may be used by the Software to build and train the Project's statistical market-comparison model where the applicable source permits such use.

The reference U.S. implementation uses public SEC/EDGAR filing information for this purpose.

The model may use financial information from a selected sample of companies to estimate statistical characteristics of that sample.

Its purpose is to provide a quantitative reference describing how an observed company result relates to the selected comparison universe.

The comparison with the universe can suggest the reasonableness of a financial statement, given users a tool to investigate the possibility of  errors on the data extraction made by SEC. However this is just hold true when the sample selected to build the prior is sufficientily representative of the studied market. A low or high likelihood of an event does not directly implies in an error, it simply indicate an unusual event that must be investigated in order to grant a sound study.

The choice of the sample to represent each economic sector is up to the user. The provided standard values are simply an example of how to use it.

---

# 15. User-Defined Comparison Universe

Users may configure the companies included in the statistical comparison universe where permitted by the Project license.

Changing the sample changes the population against which the analyzed company is compared.

Consequently:

```text
different company sample
        ↓
different estimated distribution
        ↓
different relative position
        ↓
potentially different analytical conclusion
```

A model trained on one selection of companies must not automatically be interpreted as representing every company operating in an economic sector.

Users conducting legitimate non-commercial research should select a comparison universe that reasonably represents the market or population they intend to study.

---

# 16. Market Characteristics Produced by the Statistical Model

The statistical model estimates patterns based on the information and company sample supplied to it.

Those outputs may indicate:

* the relative position of an observed result;
* how common or unusual an observed value appears within the selected sample;
* estimated market characteristics;
* financial tendencies represented by the sample;
* deviations from the modeled comparison universe.

These outputs are analytical estimates.

They do not create ownership over the underlying economic reality or over facts concerning the market.

Users are encoraged to add a few outliers (companies that performe better or worse that the average market results) to the prior in order to create a distribution that can represent a broader set of representations. For example, if you are studing a market of unicorn startups that just got listed in the market you may add companies that rave a reasonable better/worse performance to represent the cases of low or high performance.

---

# 17. No Exclusive Ownership of Market Behavior

A user have rights in original material they independently create, such as their own written research, subject to the Project license and any discoveries made using a model with they own custom prior.

Using the Software to estimate a distribution does give a user exclusive ownership by the full extension of the law over:

* the economic sector representation;
* general market behavior description;
* independently observable economic relationships.

---

# 18. Commercial Exploitation of Model Outputs

The public Project license does not grant permission to commercially exploit the Project's model implementation or its generated analytical outputs.

A user may not rely on possession of the underlying public data as a basis for claiming that commercial use of the Software's protected implementation is automatically permitted.

Commercial uses including:

* commercial market benchmarking;
* competitor analysis;
* pricing analysis;
* paid market research;
* commercial financial reports;
* commercial strategic analysis;
* consulting services;
* internal corporate analysis;

remain subject to the commercial-licensing requirements established elsewhere in the Project documentation.

A Commercial Agreement may separately establish rights concerning customized model implementations and outputs.

---

# 19. No Republishing of Retrieved Datasets as a Project Output

Users must not represent the Project as granting them rights to republish or redistribute a retrieved dataset where those rights do not otherwise exist.

Users must not:

* claim authorship of source data they did not create;
* falsely identify retrieved source data as their own proprietary dataset;
* remove required provider attribution;
* redistribute protected datasets contrary to provider terms;
* commercially resell a cached Project database without the necessary rights;
* commercially resell a trained model with a custom prior.

This restriction does not prohibit lawful citation or use of information that applicable law or the applicable source independently permits.

---

# 20. Statistical Training Dataset

The collection of financial observations used to train or fit the Project's statistical model exists for analytical processing.

Users must not treat availability of that training dataset through the Software as permission to:

* sell the retrieved dataset;
* publish it as their own dataset;
* claim authorship of source observations;
* sublicense rights belonging to source institutions;
* remove source attribution.

Where public source information may independently be accessed or reused, users remain free to exercise whatever rights the original source itself grants.

The Project license neither expands nor reduces rights independently granted by the original source.

---

# 21. Non-Commercial Academic and Individual Use

The Software may be used for permitted:

* individual research;
* educational study;
* academic research;
* scientific research;
* market studies;

subject to:

1. the Project's applicable non-commercial license;
2. the terms applicable to every data provider;
3. the restrictions applicable to third-party models;
4. applicable mandatory law.

Permission granted by the Project does not override a third-party provider restriction.

---

# 22. Academic Attribution

Where academic, scientific, educational, or individual research produces publicly presented material materially based on the Project, reasonable and visible attribution must be provided.

Attribution should identify:

* the Project;
* the Original Author and Licensor;
* materially used Contributor components where appropriate.

Applicable external data sources should also be cited according to their own attribution requirements.

Examples include:

* papers;
* theses;
* dissertations;
* articles;
* presentations;
* slides;
* conference posters;
* books;
* research reports;

The attribution does not need to dominate the material, but it must be reasonably visible.

---

# 23. Financial-Statement Extraction Is Not Error-Free

Financial-statement information presented by the Software may contain errors.

Potential causes include:

* source-reporting errors;
* inconsistent issuer filings;
* filing amendments;
* differences between fiscal periods;
* XBRL tagging differences;
* alternative company reporting structures;
* extraction errors;
* mapping errors;
* normalization errors;
* unit interpretation;
* missing data;
* duplicated observations;
* selection of an inappropriate reporting period;
* differences between GAAP and non-GAAP concepts;
* other processing limitations.

The presence of a value in the Software must therefore not be interpreted as a guarantee that the value perfectly reproduces the issuer's original financial statement.

---

# 24. Original Filing Is the Primary Verification Source

Where a financial value is material to an analysis, users should verify it against the original source if they observe abnormal results.

For U.S. public companies, appropriate verification may include:

* the original filing available through SEC/EDGAR;
* the company's officially published financial statements;
* the company's investor-relations materials where appropriate.

The Project's normalized database is an analytical convenience and must not be treated as a replacement for the legally published source document.

---

# 25. Trend Processing and Isolated Data Errors

The Project may apply trend-based processing to financial information.

Using a financial history rather than relying entirely upon a single snapshot may reduce the influence of some isolated extraction errors or unusual observations.

However, trend processing is **not an error-correction system**.

It does not prove that an observation is correct.

It does not guarantee that an incorrectly retrieved value will be detected.

---

# 26. Outliers

Where an erroneous or abnormal observation is sufficiently large to constitute an outlier, smoothing or trend adjustment may reduce its influence but may not eliminate it.

For example:

```text
normal observations
        ↓
one incorrectly extreme observation
        ↓
trend smoothing
        ↓
reduced influence
        ≠
zero influence
```

An extreme incorrect observation can therefore still materially affect:

* calculated trends;
* derived ratios;
* risk scores;
* comparison results;
* generated explanations.

---

# 27. Verification of Material Deviations

The Original Author and Licensor strongly recommends verification of the original financial statements whenever the Software reports a result that appears materially inconsistent with:

* the company's historical behavior;
* economically plausible values;
* the selected market comparison;
* other reliable information available to the user.

A large deviation may represent a genuine company-specific event.

It may also indicate:

* incorrect extraction;
* an inconsistent filing;
* an unusual accounting event;
* a unit problem;
* missing context;
* another data-quality problem.

The Software cannot determine with certainty which explanation applies without appropriate human review.

The usage of the statistical model to estimate the likelihood of the outlier is recomended, but the usage of the model is a good approach if and only if the selected prior is a good representation of the market. 

---

# 28. Market Model Is a Comparative Proxy

The Project's market model is intended to provide a comparative statistical proxy.

It does not establish how an individual company **must** behave.

Companies have individual characteristics and idiosyncrasies including differences in:

* management;
* capital structure;
* business model;
* geographic exposure;
* customer composition;
* financing;
* operational efficiency;
* competitive position;
* accounting structure;
* strategic decisions;
* company-specific events.

Consequently, an unusual result is not automatically an incorrect result. It is just an indicator that a indepth check must be made.

---

# 29. Common Market Influences

Despite company-specific differences, companies operating within a shared economic environment may be exposed to common factors.

These may include:

* macroeconomic conditions;
* interest rates;
* inflation;
* consumer demand;
* financing conditions;
* sector-specific demand;
* changes in economic activity;
* other common market influences.

Companies in the same sactor also share inherent charecteristics of the business, making the model a good representation of those general characteristics.

The Project uses statistical comparison to provide context about whether a company's observed behavior appears consistent or inconsistent with the characteristics represented in the selected comparison sample. 

---

# 30. Abnormal Results

A result that differs materially from the modeled market distribution may indicate an unusual company-specific condition.

It does not prove that the result is incorrect. 

Similarly, an observation that falls near the center of the estimated distribution does not prove that the underlying source data is correct.

The statistical model provides comparative evidence, not certainty.

---

# 31. Distribution and Percentile Interpretation

Where the methodology expresses an observation relative to a statistical distribution, the location of the observation within that distribution provides information about how common or uncommon the result appears in the selected sample.

For example, depending on the metric and methodology:

```text
selected market sample
        ↓
estimated distribution
        ↓
company observation
        ↓
relative percentile / likelihood
```

The resulting position may provide evidence that the observation is more or less consistent with the modeled market characteristics.

It does not establish the factual correctness of the source observation.

---

# 32. Statistical Prior

Where the Project uses a prior or comparable probabilistic mechanism based on the selected company sample, that prior represents information derived from the selected sample.

Its usefulness depends materially upon whether the sample reasonably represents the market being studied.

A poorly selected comparison universe may produce misleading probabilities or relative positions.

Users who customize the model are responsible for selecting a comparison universe appropriate to the research question.

---

# 33. Sample Dependence

The model must not be interpreted as describing the entire economic market merely because it has been trained on a subset of companies.

The selected sample may contain:

* selection bias;
* sector imbalance;
* size imbalance;
* geographic imbalance;
* survivorship effects;
* missing companies;
* insufficient observations;
* unusual periods.

The resulting statistical distribution describes the information represented by that sample.

Its generalization to a broader market requires human judgment.

---

# 34. Data Availability and Confidence

The Software may calculate a confidence, reliability, or data-availability measure.

Its purpose is to indicate the degree to which information expected by the methodology was available for calculation.

The measure should not be interpreted as a guarantee that the source data is correct.

It also must not be interpreted as the probability that the final financial-risk assessment is correct unless the documented methodology expressly supports that interpretation.

---

# 35. Missing Financial Measures

Each expected financial measure describes a different aspect of a company's financial condition.

Missing information therefore reduces the information available to the model.

Where the methodology permits a score to be calculated despite missing measures, the corresponding confidence or availability measure should reflect that reduced information coverage.

The ability to produce a score from incomplete information does not mean that missing information is irrelevant.

In sector specific calculations the inpact of the missing mesure will be weighted by the sector weights on each group of features.

---

# 36. Derived Metrics

The Software may calculate derived metrics, ratios, trends, adjustments, scores, percentiles, and other analytical measures from retrieved source information.

Such derived values are Project calculations.

They are not necessarily values reported by:

* the company;
* the SEC;
* a macroeconomic institution;
* a data provider.

The Software must distinguish, where reasonably practical, between:

**Source Data**
values retrieved or normalized from an external source;

and:

**Derived Data**
values calculated by the Software.

---

# 37. No Provider Endorsement

Use of data from an external source does not imply that the source:

* endorses the Project;
* validates the methodology;
* verifies the Software's calculations;
* approves its conclusions;
* sponsors the Software.

Project-generated metrics, scores, trends, comparisons, and narratives are the result of Project processing and must not be attributed to the external data provider as if that provider generated or approved them.

---

# 38. User Responsibility

Users are responsible for using and interpreting the Software consistently with:

* the Project documentation;
* the applicable license;
* provider terms;
* applicable law;
* the documented methodology.

The Project provides:

* methodological documentation;
* source provenance where available;
* data-quality controls;
* retrieval safeguards;
* confidence or availability measures;
* statistical comparison mechanisms;
* mandatory interpretive warnings.

These mechanisms are intended to assist responsible interpretation.

They do not eliminate the need for human judgment.

In cases where the applied legislation requires a certified professional to generate economic analysis for comercial usage the prospect contractor is entitled to ensure that the Software is only used by such professionals. 

---

# 39. Responsibility for Final Analysis

The user remains responsible for conclusions that the user draws from:

* source data;
* derived metrics;
* ratios;
* trends;
* financial-risk scores;
* macroeconomic analysis;
* confidence scores;
* statistical comparisons;
* language-model explanations;
* any other analytical Software output.

This allocation of responsibility applies to the maximum extent permitted by applicable law and does not attempt to exclude responsibilities that mandatory law may independently impose on another party.

---

# 40. Documentation Must Be Considered

Users should not interpret an isolated Software output without considering the documented methodology.

In particular, users must consider:

* how trends are calculated;
* what the confidence measure represents;
* which companies formed the comparison sample;
* which observations were available;
* whether values were adjusted;
* which data sources were used;
* known limitations;
* whether a result should be verified against the original filing.

The Software's analytical outputs are intended to be interpreted together with this documentation.

The Software is responsible for the provision of  the necessarie tools to execute the analysis, but the responsability of correcct usage and interpretation relies on the user.

---

# 41. Commercial Use

Commercial use of source information and Software-derived information requires two independent questions to be answered:

### A. Does the Project permit the intended Commercial Use?

Commercial rights in the Software require the applicable Commercial Agreement.

### B. Does the data provider permit the intended use of its information?

A Commercial Agreement with the Original Author and Licensor does not grant third-party data rights.

Both requirements must be satisfied.

---

# 42. Commercial Data-Source Review

Before a commercial deployment, every materially used external data source must be reviewed again.

The review should consider:

* current provider terms;
* commercial-use rights;
* storage rights;
* caching rights;
* redistribution rights;
* derived-data rights;
* AI-processing rights;
* attribution requirements;
* API requirements;
* licensing fees;
* license to process, transform, and analyze the data;
* territorial restrictions.

A data provider suitable for the public non-commercial Project may be unsuitable for a commercial deployment.

Where necessary, the provider must be replaced.

---

# 43. Future Data Sources

The current inclusion of SEC and FRED integrations does not mean that the Software is intended exclusively for the U.S. market.

The Software architecture may be extended to other:

* countries;
* financial markets;
* regulatory systems;
* accounting systems;
* macroeconomic providers.

The insertion of a new data provider for the same market generates a conflict in the resercher agent. In those cases the standard data provider must be the one that was first integrated in the Software and the usage of the alternative data source must be explicitly required by the user on the planner agent.

The base Software provides interfaces in order to standarize the implementation of new data providers.

Any new data source must undergo a reasonable good-faith review before inclusion in the official Project.

The applicable documentation must identify the source's known restrictions.

---

# 44. Changes in Provider Terms

External providers may change:

* licenses;
* API conditions;
* caching rules;
* commercial restrictions;
* AI restrictions;
* attribution requirements;
* availability.

A data integration approved at one point in time may therefore later become incompatible with the Project.

The Project may disable, modify, replace, or remove a data source when required.

---

# 45. Compliance Takes Priority Over Provider Continuity

The Project does not guarantee continued support for a particular provider.

Where continued use of a provider would conflict with applicable terms, the preferred response is to:

1. disable the incompatible functionality;
2. identify a lawful alternative;
3. implement an appropriate replacement;
4. update the applicable Project documentation.

Maintaining compatibility with a provider does not take priority over legal compliance.

---

# 46. Current SEC Compliance Status

As of this version of this document, SEC/EDGAR public filing content is expressly described by the SEC as free to access and reuse.

The Project therefore treats SEC/EDGAR as an approved source for its current non-commercial financial-statement retrieval, local caching, deterministic analysis, and statistical-model workflows, subject to applicable SEC access policies and the other restrictions contained in the Project license.

This status must be reviewed if the relevant SEC policies change.

---

# 47. No Guarantee of Source Accuracy

Neither inclusion of a source in this document nor approval by the Project constitutes a guarantee that the source information is accurate, complete, current, or appropriate for every analytical purpose.

External information may be:

* corrected;
* revised;
* restated;
* delayed;
* incomplete;
* incorrectly tagged;
* withdrawn.

Users must consider these limitations when interpreting Software outputs.

---

# 48. Relationship With Mandatory Law

This document is intended to establish the Project's data-use rules consistently with applicable law and provider terms.

It does not claim to override:

* copyright law;
* database rights;
* contractual restrictions;
* privacy law;
* provider terms;
* regulatory requirements;
* other mandatory applicable rules.

Where a provision of this document conflicts with mandatory applicable law or a binding third-party condition governing material the Project does not own, the applicable mandatory rule or third-party right prevails to the extent legally required.

---

# 49. Non-Professional Drafting Notice

This document was prepared by the Project author without professional legal representation.

It records the Project's intended data practices and restrictions in good faith.

It does not constitute a guarantee that every possible future use of every source is legally permissible.

External provider terms must be reviewed as the Software evolves.
