# Contributing

**Document Version:** 0.1
**Project:** `METRION`
**Original Author and Licensor:** `Breno Silva e Pires`

Thank you for considering contributing to this project.

This project is distributed as **source-available software for permitted non-commercial uses**. It is not distributed under a conventional open-source license, and contributions are accepted under the intellectual-property and use conditions described in this document and the accompanying project documents.

By submitting a Contribution, you acknowledge that you have read and understood the applicable project documentation, including:

* `LICENSE.md`;
* `NOTICE.md`;
* `TERMS_OF_USE.md`;
* `COMMERCIAL_LICENSING.md`;
* `DISCLAIMER.md`;
* `FINANCIAL_USE_NOTICE.md`;
* `METHODOLOGY.md`;
* `DATA_SOURCES.md`;
* `THIRD_PARTY_NOTICES.md`;
* `MODEL_PROVIDERS.md`;
* `CONTRIBUTOR_AGREEMENT.md`;
* `CONTRIBUTORS.md`;
* `MARKET_EXTENSIONS.md`.

Where there is a conflict between this document and a separately executed Contributor Agreement, the executed Contributor Agreement governs the Contributor's applicable rights and obligations.

---

# 1. General Contribution Philosophy

The purpose of accepting Contributions is to improve the Software while preserving clear ownership, attribution, legal compliance, methodological transparency, and the non-commercial nature of the publicly licensed project.

Contributions are welcome when they improve areas such as:

* financial-data retrieval;
* macroeconomic-data retrieval;
* support for new markets or jurisdictions;
* deterministic financial metrics;
* deterministic risk-score calculations;
* deterministic macroeconomic-score calculations;
* confidence or data-availability measurements;
* trend-analysis methods;
* testing;
* validation;
* documentation;
* user interfaces;
* database infrastructure;
* performance;
* security;
* model-provider integrations;
* non-commercial academic functionality;
* explainability;
* internationalization;
* reproducibility.

A Contribution must not intentionally introduce functionality that conflicts with the permitted uses or restrictions established by the project.

A contributor may extend the software current analysis capabilities, but they are responsible to ensure that this methodology is aligned with fair market rules and legal procedures. For example a Contributor may add the capability of analyzing data imported from files instead of APIs, whoever the Contributor is the responsible to grant the data ownership is not transpassed and that it's not been shared outside of the user's PC.

---

# 2. Ownership of the Original Software

The Original Author and Licensor retains all applicable intellectual-property rights in the Original Software.

A Contributor does not acquire ownership of pre-existing Original Software merely because the Contributor:

* downloads it;
* forks it;
* modifies it;
* submits a pull request;
* reviews it;
* maintains part of it;
* contributes additional code;
* extends it to another market;
* creates a compatible data connector;
* retrains a model supplied by the project;
* incorporate new analysis methodologies.

The Original Software remains subject to its applicable license.

---

# 3. Ownership of Contributions

A Contributor retains applicable intellectual-property rights in original copyrightable material created by that Contributor, unless a separate written agreement expressly states otherwise.

Acceptance of a Contribution into the official project does not, by itself, transfer ownership of the Contributor's original Contribution to the Original Author and Licensor.

Likewise, ownership of a Contribution does not give the Contributor ownership over the Original Software.

The intended ownership structure is therefore:

```text
Original Software
    → Original Author and Licensor

Contributor A's original Contribution
    → Contributor A

Contributor B's original Contribution
    → Contributor B
```

A combined version of the Software may contain intellectual property belonging to more than one rightsholder.

Comercial purpose usage of any components or extensions of the Software cannot be negotiated without the inclusion of the base code owned by the Original Author and Licensor.

In cases where a comercial usage is beeing negociated by the Original Author and Licensor and involved Contributors the designed share of each part is not defined by number of code lines, commits or pull requests. It must be agreed on upon all involved parts. In case one of the parts does not agree with the terms the software can be comercialized without its feature/component, but a similar one can be developed by the others as long as they don't make an explicit copy, respecting the intelectual property of the owner of the feature that does not want to enter in a comercial agreement.

Contributions related to data providers maintaing the ownership of the data to its original owners. The Contributor holds intelectual property only on the extraction method code.

---

# 4. Permission Required to Include Contributions

A Contributor must have the legal authority to submit all material included in a Contribution.

By submitting a Contribution, the Contributor represents, to the best of their knowledge, that:

* the Contribution is their original work; or
* they otherwise have sufficient rights to submit it under the project's terms;
* the Contribution does not knowingly contain code, data, documentation, model weights, media, confidential information, trade secrets, or other material that the Contributor is not authorized to provide;
* submission of the Contribution does not knowingly violate an employment agreement, consulting agreement, confidentiality agreement, intellectual-property assignment, third-party license, or other binding obligation applicable to the Contributor.

Contributors must not submit code copied from proprietary repositories, private employer systems, restricted datasets, paid commercial products, confidential client work, or other sources unless they have documented authorization to do so.

Contributors are entitled to check the legal usage of data providers, and only add the data to the cach database in case the original owner permits it.

---

# 5. Contributor Agreement

A Contributor whose code is to be merged into the official project may be required to accept the project's `CONTRIBUTOR_AGREEMENT.md`.

The purpose of the Contributor Agreement is not to transfer ownership of the Contributor's original work to the Original Author and Licensor.

Its purpose is to establish the permissions required for the project to:

* include the Contribution;
* reproduce it;
* modify it;
* distribute it as part of the project;
* permit the non-commercial uses granted by the project's public license;
* maintain historical versions containing the Contribution;
* attribute the Contribution appropriately.

Contributor-owned commercial rights remain subject to the rules described in `COMMERCIAL_LICENSING.md` and any separately executed agreement.

---

# 6. Commercial Use of Contributor-Owned Components

Submitting a Contribution does not automatically authorize commercial exploitation of that Contribution.

Where a proposed Commercial Use materially incorporates Contributor-owned code, the necessary rights from that Contributor must be obtained before the Contribution is commercially used.

Commercial requests must initially be coordinated through the Original Author and Licensor.

The Original Author and Licensor will determine, based on the proposed implementation, which Contributor-owned components are expected to be materially used and therefore which Contributors need to participate in the commercial negotiation.

Since some data providers used in this projec prohibt comercial usage new possibilities will be analyzed by the Original Author and Licensor. The creation of a data connector used on the same market, but not from the same data provider, does not entitle a Contributor for a share in comercial negociations. The same goes for the usage of LLM models.

A Contributor whose protected Contribution is not used in the proposed commercial implementation does not automatically acquire:

* approval rights;
* veto rights;
* compensation rights;
* royalties;
* revenue-sharing rights;
* ownership rights;

in that unrelated transaction.

---

# 7. No Automatic Transfer of Contributor Rights

A Contributor's rights do not automatically transfer to the Original Author and Licensor merely because the Contributor:

* stops maintaining the project;
* leaves GitHub;
* changes contact information;
* fails to reply to a message;
* becomes inactive;
* cannot be reached;
* declines to participate in a commercial negotiation.

Silence does not constitute permission for Commercial Use.

If authorization to commercially use a Contributor-owned component cannot be obtained, the component must not be included in that commercial implementation unless another valid legal basis already authorizes the intended use.

The project may instead remove, replace, or independently reimplement the functionality without copying protected Contributor material.

---

# 8. Contributor Contact Information

Contributors whose Contributions are merged into the official project should add appropriate attribution information to `CONTRIBUTORS.md`.

At minimum, Contributors should provide:

* preferred contributor name;
* GitHub username;
* the general component or functionality contributed.
* brief explanation of the added components

A Contributor may optionally provide an email address or another contact method.

Contributors are not required to publish private personal information.

For commercial-contact purposes, GitHub may be used as the default contact mechanism where no other contact information has been voluntarily supplied.

Contributors are encouraged to keep their preferred contact information reasonably current.

---

# 9. Attribution

Contributors shall receive reasonable attribution for material Contributions accepted into the official project.

Attribution should be recorded in `CONTRIBUTORS.md` and, where applicable, `MARKET_EXTENSIONS.md`.

For academic, scientific, or educational use materially relying upon the Software, users should reasonably acknowledge:

* the Original Software;
* the Original Author and Licensor;
* materially used Contributor-owned components.

This requirement is intended to provide visible but proportionate academic recognition.

Attribution need not dominate a publication.

A short acknowledgment or citation is sufficient where appropriate.

Examples of materials where attribution may be expected include:

* academic papers;
* articles;
* theses;
* dissertations;
* presentations;
* conference posters;
* books;
* reports;
* teaching materials;
* research documentation.

A call for others to engage in the project on GitHub is appreciated.

---

# 10. Modifying Another Contributor's Component

A Contributor may modify another Contributor's code where permitted by the applicable project license.

However, modifying existing Contributor-owned code does not transfer ownership of the pre-existing material.

Where Contributor B modifies material originally created by Contributor A:

* Contributor A retains applicable rights in Contributor A's original material;
* Contributor B may retain applicable rights in Contributor B's original additions or modifications;
* neither Contributor automatically acquires ownership of the other's original material.

Where necessary, Contributors should document materially shared ownership or layered authorship in `CONTRIBUTORS.md`.

If a future commercial implementation uses protected material belonging to multiple Contributors, the necessary rights must be obtained from the applicable rightsholders.

---

# 11. Forks

Forking the repository does not transfer ownership of the Original Software.

A person creating a fork must continue to comply with the applicable license governing the Original Software.

A person who independently creates original modifications in a fork may hold applicable rights in those original modifications.

However, ownership of those modifications does not grant ownership of or unrestricted rights in the Original Software incorporated into the fork.

A fork containing the Original Software therefore remains subject to the Original Software's applicable use restrictions.

In particular, a Contributor may not convert a fork into a commercially usable version of the Original Software merely by modifying or rebranding it.

Commercial use remains subject to the applicable commercial-licensing requirements.

Uncommitted changes on a fork does not grant the author to distribute the original software plus those changes in any comercial way.

---

# 12. Legal Documents Must Be Preserved

Contributors and distributors must not remove, conceal, falsify, or materially misrepresent the legal terms applicable to the Original Software.

A Contributor may not alter the project's legal documents in a fork and claim that the altered text changes the rights granted by the Original Author and Licensor.

For example, changing:

```text
Commercial Use requires prior authorization.
```

to:

```text
Commercial Use is freely permitted.
```

does not grant commercial rights in the Original Software.

Only the applicable rightsholder may grant additional rights in material owned by that rightsholder.

Contributors may add notices applicable to their own original Contributions, provided those notices do not falsely claim ownership of or attempt to relicense material belonging to another rightsholder. However they must notice the Original Author and Licensor of their intended extension on the terms. 

---

# 13. Changes to Legal Documentation

Legal documentation may evolve as the Software gains:

* new markets;
* new data providers;
* new model providers;
* new dependencies;
* new Contributors;
* new analytical functionality;
* new technical deployment methods.

Legal documentation should be versioned.

Custom methodology must be documented since financial decisions may be made by analysing the generated reports. The users must have sufficient information to interpret the numbers they are presented.

A new Contribution that requires additional legal documentation does not automatically acquire approval merely because the documentation is expected to be updated later.

Where a proposed Contribution creates a significant unresolved legal issue, the Contribution may remain unmerged until the issue has been sufficiently reviewed.

The project does not guarantee that a new provider or feature will be legally approved immediately after implementation.

---

# 14. Contributions Adding New Data Sources

Contributions adding a new external data provider receive additional scrutiny.

A data-source Contribution must identify, where reasonably available:

* provider name;
* official source;
* API or dataset name;
* relevant jurisdiction;
* applicable terms of use;
* applicable data license;
* whether the data is public-domain, copyrighted, licensed, or subject to another known status;
* whether registration or an API key is required;
* whether each user must provide their own credentials;
* whether local caching is permitted;
* whether persistent storage is permitted;
* whether redistribution is permitted;
* whether non-commercial academic use is permitted;
* whether commercial use is permitted;
* whether use with machine learning or generative AI is permitted;
* required attribution;
* applicable rate limits;
* known restrictions on derived data;
* date on which the applicable terms were reviewed.

This information should be added to or referenced from `DATA_SOURCES.md`.

---

# 15. Responsibility When Adding Data Providers

Contributors must make a reasonable good-faith effort to verify that a proposed data-source integration complies with the provider's publicly available terms.

The Contributor must disclose any known uncertainty.

The project maintainer may independently review the source before merging the Contribution. But the responsability to check the legality of use still remains with the Contributor.

Acceptance of a connector does not constitute a guarantee that the provider's terms will never change or that every possible use of the provider's data is legally permitted.

A Contributor must not knowingly introduce a data integration that:

* bypasses authentication;
* circumvents access controls;
* violates rate limits;
* uses credentials belonging to another person without authorization;
* defeats technical restrictions;
* retrieves material known to be unavailable for the intended use;
* redistributes protected data where redistribution is prohibited;
* sends data to AI systems where the provider prohibits such processing.

Where provider terms are unclear, the safest supported implementation should be preferred.

The usage limitations of different data sources may vary with usage intent. Those must be documented on `DATA_SOURCES.md`.

---

# 16. Provider Terms May Change

External data-provider terms may change independently of the project.

A previously accepted connector may therefore later become:

* restricted;
* deprecated;
* disabled;
* replaced;
* removed.

Contributors should not assume that acceptance of a connector permanently guarantees its legal availability.

Where the project becomes aware of a credible legal or licensing conflict concerning a data source, the maintainer may disable or remove that integration while the issue is reviewed.

---

# 17. Removal of Questioned Data Integrations

If a data provider, rightsholder, regulator, Contributor, user, or other credible party reports a potential legal problem involving a data-source integration, the project may:

* temporarily or permanently disable the connector;
* prevent new retrievals;
* remove the connector;
* replace the provider;
* update attribution;
* change caching behavior;
* change supported uses;
* revise documentation.

The project will make reasonable efforts to respond to credible notices in good faith.

The project cannot remotely delete information already lawfully stored on independent user devices.

Users remain responsible for complying with applicable legal requirements concerning data stored on systems under their control.

In case a misusage of data is truly identified the Software will make a patch to remove restricted data extractors, deletion of records stored in local databases (for those users that update to the patch). The Software also commits to inform the users about the data misusage and encorage the download of the correction via a notice on the README file and on the project newsletter.

---

# 18. User Credentials

Where a data provider requires individual credentials, the Software should normally require each user to provide their own authorized credentials.

Contributors must not commit:

* API keys;
* passwords;
* secret tokens;
* private certificates;
* session credentials;
* private provider accounts;

to the repository.

Credentials should be stored using appropriate local secret-management mechanisms. Preferably on the .env file.

Where a provider permits anonymous access, no user account requirement needs to be artificially introduced.

When a new component that requires an acess key is added to the Software the Contributors are encoraged to add an explanation of it on the .env.example file and create fields for attribute configuration on the Settings page.

---

# 19. Third-Party Data Ownership

Contributors must not imply that the project owns third-party datasets merely because the Software:

* retrieves them;
* caches them;
* transforms them;
* calculates metrics from them;
* includes them as inputs to analytical processes.

The project grants no rights in third-party data that the project does not legally control.

Data rights remain subject to the applicable source, provider, law, license, contract, or public-domain status.

Derived calculations must also respect any applicable contractual restrictions imposed by the relevant data provider. 

Derived metrics generated by third part data is not owned by the data providers by the extend of the applicable law. The calculation methods ownership are still hold by the Original Author and Licensor and/or involved Contributors. However the original data owners are entitled to ask the Original Author and Licensor and/or project Contributors to remove the usage of their data, thereby making the derived metric unavalible.

---

# 20. Database and Cache Contributions

The Software may use local databases or caches to reduce unnecessary external API calls and improve performance.

Contributions affecting persistent storage should:

* avoid unnecessary retention;
* preserve relevant provenance;
* record source/provider information where appropriate;
* record retrieval timestamps where appropriate;
* avoid centrally collecting user data unless explicitly required;
* protect credentials;
* follow the applicable provider's caching and storage rules;
* avoid redistributing provider data where redistribution is not permitted.

Where data is stored locally on the user's device, Contributors should preserve the principle that the user controls that local storage while third-party rights in the underlying data remain unaffected.

The stored data cach shold always reflect the original data fetched from the data provider, thereby respecting their intelectual properties. Any manipulation of the data for the creation of metrics, scores or any kind of analysis should only be done outside the cache database and respecting the usage rules from the data providers.

---

# 21. Chat and Session Data

Contributions involving conversational features should preserve the project's privacy-oriented design unless a deliberate project-level change is approved.

Where the official architecture provides temporary session caching without persistent chat-history storage, Contributions must not silently introduce permanent remote storage of user conversations.

Any proposal to persist or transmit conversation history must clearly document:

* what is stored;
* where it is stored;
* for how long;
* for what purpose;
* whether third parties receive it;
* what legal terms apply.

Such a change may require separate privacy documentation before acceptance.

In case of comercial usage those terms may be revised for the interested third part to enable usage audition.

---

# 22. Third-Party Libraries

Contributors may add third-party libraries only when their licenses are reasonably compatible with the project's intended distribution and use model.

Before adding a significant dependency, the Contributor should document:

* library name;
* version;
* license;
* source repository or official distribution location;
* important attribution requirements;
* known redistribution restrictions;
* known commercial-use restrictions.

Dependencies with unclear, incompatible, or unusually restrictive licenses may be rejected.

The python version used on the project may not be changed by any Contributor except the Original Author and Licensor. Those main changes will be discussed on the internal GitHub issues forum and reported on the README file and project newsletter.

---

# 23. AI and Text-Generation Models

The Software may support third-party language models or other AI systems used to present deterministic analytical results in natural language.

The Software also use language models to extract data from users' interactions with the AI chatbot, such as tickers, company names, etc. Language Models may make mistakes when extracting those values, since their information is limited by the data available untill their training time. The retrived values can be visualized if the development mode is activated on the Settings page. However the values can be explicitly setted by the user if the prompt gives all the information righthanded instead of letting the model infer them.

A Contribution integrating a new model or provider must identify:

* model name;
* model version where applicable;
* provider;
* license;
* acceptable-use policy;
* whether local execution is supported;
* whether data leaves the user's machine;
* whether commercial use is allowed;
* applicable attribution requirements;
* known restrictions affecting financial use;
* known restrictions affecting data supplied to the model.

Model integrations must be documented in `MODEL_PROVIDERS.md`.

The project does not acquire ownership of third-party models or model weights merely by integrating them.

Integrated models must be added to the model selection configuration page and the used model name should be presented on the navigation sidebar.

In case any Contributor implements the usage of a paid model any required configuration must be added to the Settings page and a toogle buttom to switch between a local model to a proprietary one must be implemented.

The costs of usage of any models is totaly in charge of the user, be it non-comercial or comercial. The software just provides a plataform for models' usage, but does not hold responsability on any associated costs.

---

# 24. Deterministic Analytical Logic

Financial metrics, financial risk scores, macroeconomic scores, confidence measures, and other core analytical calculations should remain deterministic unless a deliberate methodological change has been reviewed and accepted.

Economic theory must be held into account on the development of new features. The methodology can be derived from any school of Economic though, as long as it is documented in `METHODOLOGY.md` in a way users can be informed of how numbers are generated and can comprehend the decisions they are making based on the generated reports. But remember that we always must remain ethical when generating analysis and reports. Any numbers manipulation or calculation that masks the true performance of a company should not be made. Inclusions of methodologies that analize different aspects of a company evolution throw time are incoraged, as long as a notice of what differs from mainstream analysis should be added to the report in order to prevent the user to make analysis based on assumptions that are not hold on that report. All chains of though are welcome as long as they does not represent any discrimination principles of any kind. Diversity of thoughs are incoraged, discrimination is not! 

Language models should not silently replace deterministic score calculations. They may be used to transcript the financial statements and metrics to natural language or highlight characteristics based on deterministicaly calculated numbers. However LLM models should not be used to make economic analysis.

Where an LLM is used, its intended function is primarily explanatory presentation of already calculated results. 

Contributors adding analytical functionality must make clear whether a result is:

* directly reported data;
* mathematically derived;
* statistically estimated;
* model-generated;
* trend-adjusted;
* economicly sound;
* LLM-generated prose.

This distinction must remain auditable in cases of negotiated comercial usages. The Software does not yet contains a memory of analysis and conversations with the Agent.

---

# 25. Mandatory Warnings Must Not Depend on an LLM

Mandatory legal, methodological, and prohibited-use notices must be generated or appended deterministically by the application.

A Contribution must not make required warnings dependent solely upon an LLM instruction or prompt.

The preferred architecture is:

```text
deterministic analytical calculations
        ↓
LLM explanatory narrative
        ↓
application-controlled fixed notices
        ↓
final output
```

Mandatory warnings must remain applicable regardless of whether an LLM-generated section independently repeats them.

Data sources creditis should be added as a warning if required by the data provider. The responsability of adding those are held by the Contributor that added the data source. Original Author and Licensor may look up for the requirement of credits and legality of the data extractor feature, however he is not obligated to do so. This will be a work made in good faith on his expare time, meaning that he can fails to track problemns with the legality of the data usage.

---

# 26. Trend-Based Methodology

Contributors must provide accurate disclosure on the used methodology, highlighting if the analysis is made by a snapshot, a trend or  an adjusted trend. In case of an adjusted trend the methodology and its implications to the overall analysis should be brifly explained.

Changes to trend calculation, smoothing, weighting, or adjustment must be documented.

A Contributor must not present a trend-adjusted result as if it were simply the unadjusted value directly reported in a financial statement.

Changes affecting methodology should include appropriate:

* tests;
* documentation;
* assumptions;
* limitations;
* implications on the results;
* configuration options.

---

# 27. Confidence and Data-Availability Measures

Where the Software reports a confidence, reliability, completeness, or data-availability score, Contributors must not represent that measure as a probability that the analytical conclusion is correct.

In case a confidence score that grants the probability of the score beeing right the responsability for any decisions made based on that is hold by the Original Software and Licensor or the Contributor that implemented that feature. However this only hold for comercial usage, since the intended Software distribution is for individual studies, not actionable financial assets exchange or portfolio alocation. In case of academic studies the creation of such scores can be used to support the studie correctness, however any other Contributors other them the researchers are responsible for those results and can not be questioned about it's correctness. 

A confidence score may instead represent the extent to which expected inputs were available for the calculation.

Changes to confidence methodology should document:

* required inputs;
* weighting;
* handling of missing values;
* calculation method;
* interpretation.

In any applicable case the weights associated with the economic sectors must be used in the construction of the confidence scores in order to maintein coherence throw the outputed numbers.

---

# 28. Configurable Scores and Weights

New scoring methods added to the official project should, where technically appropriate, preserve configurability rather than hard-coding assumptions that may vary across markets or sectors.

Where a score depends on sector weights, Contributors should use the project's centralized configuration system for those weights unless a justified methodological reason requires another implementation.

Contributors must document deviations from the established scoring architecture.

New scoring functionality must not silently change the meaning of existing published scores.

In case weights configurations' are not availible on the Settings page or in any configuration file please document it under the `METHODOLOGY.md` file. If possible also give a brief explanation of what that configurable value alters on the analysis. If the usage of those weights changes a lot the perspective generated on the analysis you must add a disclaimer in the end of generated reports that use it.

---

# 29. Competitor Analysis

The Software in its current state is able to generate comparisons between a company and a subset of companies used to represent an economic sector or competitors of interest based on the usage of its statistical model.

The original subset of companies were selected to give a broad prospect of their market, including top tier companies and its competitors as well as less known companies. This set was selected to generate a greater variability among the data used to construct the prior that represents market dynamics, where the modeled market consists solely of publicly traded companies.

The Software is provided with a pretrained model, but those can be changed by any users as long as their usage is non-comercial. Here comercial usage is refered as any act that gives the Software user profit or comercial advantage, possibility of generating comercial transactions with other persons or institutions, any kind of advantage that may generate gains, being those gains financial or not.

The retraining of this model with intent of comercial usage requires a comercial usage license, as stated in `COMERCIAL_LICENSE.md`.

All the following activities and similar usages are considered an intent of comercial usage and require an comercial license aggrement.

* study competitors;
* study markets characteristics;
* strategic decision support;
* comparison of company size against competitors;
* creation of pricing and brand positioning strategies based on its strengt agains its competitors of any kind;
* study of related industries market characteristics;
* any retrained that generates any sort of gains.

These usages must be negotiated with the Original Author and Licensor and related Contributors.

Any retraning for personal studies is permited as long as its not used to make financial decisions. Academic usage is permited in all cases, except when the research is sponsored by a third part that expects any sort of gains based on the usage of research results.

When using the statistical model its advisable to refer which companies were selected to generate the market subset and its choice criteria, However this is not mandatory.

Model's users must comprehend that the companies selected to represent the sector biases the results of the study. Therefore the user must select a population that is most suited for its study. For example if a user wants to study the market characteristics of well stablished companies it is not wise to use startups or companies that just got listed on the market. The construction of the prior is the most sensible part of the analysis and must be constructed with coherent representatives of the desired study population.

---

# 30. Investment Advice and Securities Decisions

Contributions must not intentionally transform the publicly licensed Software into:

* an investment-advice system;
* a trading-recommendation system;
* a buy/sell/hold system;
* a portfolio allocator;
* an automated securities decision-maker;
* a credit-rating service;
* a system that executes securities transactions.

The Software's analytical outputs must not be represented as recommendations to buy, sell, hold, short, subscribe to, redeem, or otherwise transact in securities.

Any future proposal to add functionality materially related to regulated financial activities requires separate legal, methodological, and project review before acceptance.

A contribution will not be accepted merely because it contains a disclaimer if its actual functionality conflicts with the project's prohibited-use policy.

Economical advisory is only permithed by professional Economists, therefore the software must remain as a study assistent tool rather than a trading advisor.

---

# 31. Human Judgment

Contributors should preserve the principle that the Software assists human analysis rather than replacing human judgment.

Interfaces and reports should avoid language falsely implying that the Software makes authoritative business, financial, legal, investment, or regulatory decisions.

Where analytical uncertainty exists, the Software should communicate that uncertainty appropriately.

Scores and any other numbers presented by the Software, unless stated so by a deterministic text generator, are guides for the analysis, but must not be comprehended as the final decision output. 

Economic analysis requires qualitative reserch as well as quantitative investigation, therefore an decision never must be made relaying only on the quantitative side of the analysis. An extensive economic study includs geopolitics analysis, market behavioral movements such as trends or changes in brand perception caused by external effects. The Software is only designed to speed up the quantitative part, while providing a quick glance of the company performance. The extension of the research and the results of any decisions made by the final users rely on them. 

---

# 32. Market Extensions

Contributions extending the Software to another country, jurisdiction, financial market, reporting system, or economic-data environment should be documented in `MARKET_EXTENSIONS.md`.

A market-extension entry should identify:

* market or jurisdiction;
* Contributor;
* GitHub username;
* major components added;
* major data providers;
* applicable provider restrictions;
* date of introduction;
* relevant methodology differences;
* applicable law enforcements.

Market-specific Contributions may remain the intellectual property of their applicable Contributors.

The Original Author and Licensor does not acquire ownership of those original Contributions merely because they are integrated into the official repository.

Comercial usage in other markets and jurisdictions must also include the Original Author and Licensor and involved Contributors in the negociation based on the `COMERCIAL_LICENSE.md` file guidelines.

---

# 33. Non-Exclusive Market Support

Creating support for a particular jurisdiction or market does not give a Contributor exclusive ownership over the abstract idea of supporting that market.

For example, creating a connector for a Brazilian financial-data provider does not prevent another Contributor from independently creating a different Brazilian connector.

Where an independent replacement does not copy protected material from the first implementation, ownership of the earlier implementation does not automatically extend to the replacement.

---

# 34. Scientific and Academic Contributions

Academic Contributions are welcome.

A university, student, researcher, laboratory, or non-profit research group may contribute under the same ownership principles applicable to other Contributors, subject to any rights belonging to the institution, sponsor, employer, or funding body.

Before contributing, academic Contributors should verify whether their institution claims ownership of research software or requires approval for public distribution.

A Contributor must not falsely represent institution-owned work as personally owned.

Where sponsored academic research is involved, the Contributor must identify any material restrictions that could affect inclusion of the Contribution in the project.

Academic users must credit the Original Author and Licensor and involved Contributors on the output of their study, let it be a simple assigment, a thesis, a book or any kind of output generated with the help of the Software reports, models and/or source code. The credit does not need to be made into important parts of the academic production, it just must aknowledge  the usage the Software in order to make it community grow and make enhancements possible.

---

# 35. Sponsored Research

Commercial sponsorship does not automatically prohibit a research Contribution.

However, Contributors must disclose material sponsorship arrangements where the sponsor:

* owns the resulting code;
* receives exclusive rights;
* receives preferential commercial rights;
* imposes publication restrictions;
* receives proprietary analytical outputs;
* controls licensing of the Contribution;
* have any kind of financial gains or enhance its competitive advantage.

A Contribution cannot be accepted under terms incompatible with the project's public licensing framework.

A sponsored academic research is able to use the software on it as long as an aggreement of the Original Author and Licensor and involved Contributors with the sponsors is made beforehand. In that case the researches will also be included on comercial licensing discussion and be entitlede for a share for their work. 

It's important to notice that the shares on any comercial licensing aggreement is not based on the number of code lines, commits or the number of features. They must be aggreed on by all the parts that hold intelectual property. Since the code base is generated by the Original Author and Licensor the Software or any of its parts can be sold without the inclusion of the Original Author and Licensor in the negotiation. 

To recognise the work of researchers and their advancement for science they are entitled to an equal share as the biggest one in the comertial usage partition.

---

# 36. Documentation Requirements

Substantial Contributions should include appropriate documentation.

Depending on the change, this may include updates to:

* README documentation;
* methodology descriptions;
* data-source documentation;
* model-provider documentation;
* tests;
* configuration examples;
* attribution;
* market-extension documentation;
* migration instructions.

A technically correct change may be rejected if it materially changes legal, methodological, or data behavior without documenting that change.

The Contributor must also remember to add disclaimers on the generated reports in case of usage of non market standard method.

---

# 37. Testing

Contributions affecting core calculations should include tests demonstrating their intended behavior.

Particular attention should be given to:

* deterministic score calculations;
* trend calculations;
* missing-data behavior;
* data normalization;
* source provenance;
* sector weighting;
* configuration handling;
* confidence calculations;
* database persistence;
* provider fallbacks.

A Contributor should avoid changing a published methodology merely to make tests pass.

Where existing behavior is incorrect, the methodological change should be documented explicitly.

---

# 38. Security

Contributors must not knowingly introduce:

* hard-coded credentials;
* secret keys;
* malicious code;
* telemetry without disclosure;
* unauthorized remote access;
* hidden data collection;
* credential exfiltration;
* bypasses of provider security controls;
* malicious prompt interactions on the LLMs.

Security-sensitive Contributions may receive additional review.

Telemetry is not permited, except in cases where a comercial aggreement requires it. The Original Author and Licensor philosophy is that the Software users do it in good faith. I believe that the users are well intended and will not use the software for any malicious actions and/or use it commercialy without communicating with him. However misusage of data can be identified by the data providers with a request volum count and frequency, indicating comercial usage. The data provider probably will reach out the project owner as well as the API license used to commit such acts, making bad faith practices trackble and still preserving the privacy of users that are not involved in such activities. 

---

# 39. Privacy

Contributions should follow data-minimization principles.

Any Contribution introducing centralized personal-data processing, remote chat retention, analytics tracking, user profiling, or another privacy-relevant feature is forbiden in the non-comercial use cases.

Any changes that minimaly changes privacy settings requires a privacy noticy anouncement in the project README file and on its newsletter.

---

# 40. Branding

Contributing to the project does not grant permission to falsely represent a modified version as an official release.
d
Forks and modified distributions must not intentionally mislead users concerning their relationship with the official project.

Project names, logos, and other branding may be governed separately from the Software's source-code license.

Changes on branding can only be executed by the Original Author and Licensor.

A Contributor may accurately state that a project was derived from or based upon the Original Software where such attribution is truthful. However any software extension does not grant Contributors property of the original Software, other Contributors features. This also does not grant the Contributor the right to engage in any sort of comercial transaction involving the software or the reports generated by it without an aggreement with the Original Author and Licensor and involved Contributors.

---

# 41. Pull Request Review

Submission of a pull request does not guarantee acceptance.

A Contribution may be rejected for reasons including:

* technical quality;
* maintainability;
* methodology inconsistency;
* licensing incompatibility;
* uncertain data rights;
* model-license restrictions;
* privacy concerns;
* security concerns;
* unsupported regulatory implications;
* insufficient documentation;
* lack of tests;
* architectural inconsistency;
* conflict with the project's permitted-use model;
* generation of unfaithul comercial advantages;
* inserts any sort of ilegal activities.

No Contributor is entitled to have a Contribution merged.

---

# 42. Acceptance Does Not Constitute Legal Certification

Acceptance of a Contribution means that the project has elected to incorporate it based on the information reasonably available at the time.

Acceptance does not constitute a legal guarantee that:

* every jurisdiction permits every possible use;
* provider terms will never change;
* the Contribution cannot infringe third-party rights;
* the Contribution is only suitable for regulated professional activity;
* a future commercial implementation will be authorized.

Where a legal concern later becomes known, the project may take corrective action.

---

# 43. Good-Faith Compliance

The project is maintained with the intention of respecting applicable law, third-party intellectual-property rights, provider terms, users privacy, and Contributor rights.

Project documentation is prepared without professional legal representation and is not intended to override mandatory applicable law. Its a lawfull attemp to grant even rights to all contributors while keeping the code availible to study for the community.

If a project rule conflicts with mandatory applicable law, the mandatory applicable law prevails to the extent required.

This provision does not excuse intentional infringement, intentional misrepresentation, fraud, or knowing violation of third-party rights.

---

# 44. How to Contribute

A typical Contribution should follow this process:

1. Fork or branch from the applicable project version.
2. Implement the proposed change.
3. Add or update tests where appropriate.
4. Update relevant documentation.
5. Identify new third-party dependencies.
6. Identify new data providers.
7. Identify new model providers.
8. Update `CONTRIBUTORS.md` where applicable.
9. Update `MARKET_EXTENSIONS.md` for market-specific work.
10. Submit the Contribution for review.
11. Provide additional licensing or provenance information if requested.
12. Accept the applicable Contributor Agreement where required before merge.

---

# 45. Contribution Checklist

Before submitting a material Contribution, verify that:

* [ ] I have the right to submit this material.
* [ ] I have not included confidential or proprietary material without permission.
* [ ] I have not committed credentials or secrets.
* [ ] I have documented material third-party dependencies.
* [ ] I have documented any new data source.
* [ ] I have reviewed available terms for any new data provider.
* [ ] I have documented whether local caching is allowed.
* [ ] I have documented known redistribution restrictions.
* [ ] I have documented known AI-processing restrictions.
* [ ] I have documented any new third-party model.
* [ ] I have preserved deterministic calculation behavior where required.
* [ ] I have checked if the economics of proposed methodologies is coherent with any school. In case of an original methodology make sure you document all your assumptions and intended functionalities on `METHODOLOGY.md` file. Original content must be well explained in order to provide users with enough information to interpret results and its implications.
* [ ] Mandatory warnings do not depend solely on an LLM.
* [ ] I have documented methodology changes.
* [ ] I have added tests where appropriate.
* [ ] I have updated contributor attribution where appropriate.
* [ ] I have updated market-extension documentation where applicable.
* [ ] I understand that commercial use of the Original Software requires separate authorization. I also aggree that comercial usage of any feature build uppon the original Software or any of its Contributors require prior negotiation with all holders of intelectual property and that the feature can not be sold separetely from the project.
* [ ] I understand that I retain rights only in my applicable original Contribution and do not acquire ownership of the Original Software.
* [ ] I understand that inclusion of my Contribution does not automatically authorize its commercial use.
* [ ] I understand that reports generated using any of my features also includes my intelectual property, making the usage of those features in any comericial usage require my aggreement.
---

# 46. Questions About Contributions

Questions concerning:

* technical contributions;
* Contributor ownership;
* commercial licensing;
* data-provider compatibility;
* model-provider compatibility;
* market extensions;
* attribution;

should initially be directed to:

**Original Author and Licensor:** `Breno Silva e Pires`
**GitHub:** `brenospires`
**Contact:** `brenospires@gmail.com`

Do not submit private credentials, confidential employer information, restricted datasets, or sensitive legal documents in public issues.

The usage of this contact to send spam or other content unrelated with the project or professional or academic contact is prohibited.
