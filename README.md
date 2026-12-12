<p align="center">
  <img src="img/logo.png" alt="Metrion — Financial Intelligence" width="420">
</p>

# Metrion

**Metrion helps individual researchers and independent students of the market better understand individual companies and broader fields, so they can write non-profit research reports.**

Metrion is a local AI copilot. It reads public financial statements and macroeconomic data, calculates financial metrics and risk scores in plain Python, and then uses a local language model to explain the results in natural language.

> Metrion is a study tool. It does not give investment advice, trading recommendations, or credit ratings.

## What you can do with it

- **Study a single company.** Get a financial risk assessment or a business overview based on the company's recent annual financial statements and the current macroeconomic context.
- **Compare two companies.** Put two companies side by side on the same metrics and risk scores.
- **Review a whole field** *(planned)*. Study 3 to 9 companies one at a time, then ask for a unified review of the field. Metrion alerts you when you add the 8th company, because a session holds at most 10 analyses in memory.
- **Test future targets** *(planned)*. Estimate how likely a company is to reach given future financial metrics, and whether that supports or lowers its risk rating.

## How it works

1. You ask a question in the chat, for example *"How risky is Apple?"*.
2. Metrion retrieves financial statements from SEC/EDGAR and macroeconomic series from FRED.
3. Python code calculates the metrics, trends, and 0–100 risk scores. The language model never calculates them.
4. A local model, run through Ollama, writes the explanation from those numbers.

Coverage is currently limited to U.S.-listed public companies.

## Before you rely on a number

- Financial data extracted from filings can contain errors. Check material values against the original SEC filing.
- Scores are guides for your analysis, not decisions. A sound study also needs qualitative research.

## Setup and technical details

Installation, configuration, architecture, and tests are documented in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## License

Metrion is source-available under the **PolyForm Noncommercial License 1.0.0**.

- Personal, educational, academic, and non-profit research use is permitted.
- Commercial use requires a prior written agreement.
- Public work based on Metrion, such as papers, theses, or slides, must visibly credit the project.

See [LICENSE](LICENSE) for a summary of all terms and [legal/](legal/) for the full documents.
