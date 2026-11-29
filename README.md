# Trading Funnel Intelligence
### AI-Assisted Analytics Engineering | Financial Services Demo

> An end-to-end analytics engineering prototype demonstrating how raw trading funnel events can be transformed into trusted business metrics, validated through automated data quality checks, and translated into actionable insights.

## Demo

<img width="960" alt="Trading Funnel Intelligence dashboard demo" src="https://github.com/user-attachments/assets/9908ad2b-aa57-45fb-b542-616d9e65e4bf" />


## Business Problem

Financial services businesses need to understand where prospective clients drop out of the acquisition and onboarding journey.

This project explores the question:

**Where are we losing potential traders, and which conversion stage should the business investigate first?**

## Solution

Trading Funnel Intelligence provides:

- Synthetic trading funnel event generation.
- SQL-based analytical modelling.
- Clearly defined funnel metrics and conversion rates.
- Automated data quality validation.
- Acquisition channel performance comparisons.
- AI-assisted business commentary.
- Automated tests for analytical integrity.

## Architecture

```text
Synthetic Event Generator
          |
          v
    SQLite Database
          |
          v
     SQL Analytics
          |
          v
  Data Quality Checks
          |
          v
  Verified Business Metrics
          |
          v
   AI Insight Generation
          |
          v
   Streamlit Dashboard
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation and orchestration |
| SQL / SQLite | Analytical modelling |
| Pandas | Data processing |
| Streamlit | Interactive dashboard |
| OpenAI API | Optional AI-generated commentary |
| unittest | Automated testing |
| Git / GitHub | Version control |

## Key Analytical Metrics

The project tracks four funnel stages:

1. Visitors
2. Registrations
3. Verified clients
4. Funded clients

Each conversion metric has an explicit denominator.

- Registration conversion = Registrations / Visitors
- Verification conversion = Verified / Registrations
- Funding conversion = Funded / Verified
- Overall conversion = Funded / Visitors

The analytical model uses distinct client counts to avoid inflating conversion metrics through repeated events.

## Data Quality & Validation

Automated checks cover:

- Duplicate event identifiers.
- Missing visitor identifiers.
- Missing client identifiers.
- Invalid event types.
- Invalid funnel event sequences.

Additional unit tests verify funnel ordering, conversion rate bounds, visitor counts, and data quality.

## AI-Assisted Analytics

The optional LLM integration uses structured, calculated business metrics as context.

The intended workflow is:

1. Calculate metrics using SQL.
2. Validate metrics using Python.
3. Provide verified metrics to the LLM.
4. Generate business-facing commentary.
5. Check generated numerical claims against source metrics before publication.

AI-generated explanations are treated as hypotheses for investigation, not proof of causation.

## Running Locally

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd trading-funnel-intelligence
```

Create a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate synthetic data:

```bash
python generate_data.py
```

Run analytical checks:

```bash
python validate.py
python run_model.py
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

Launch the dashboard:

```bash
streamlit run app.py
```

For optional LLM commentary, configure an OpenAI API key using the `OPENAI_API_KEY` environment variable.

## Future Improvements

- Migrate analytical models to dbt.
- Introduce model documentation and schema tests.
- Deploy analytical workloads to AWS Athena.
- Add governed metric definitions and a semantic layer.
- Introduce natural-language querying with SQL validation.
- Add cohort analysis and acquisition channel attribution.
- Integrate dashboard deployment and CI/CD.

## Project Philosophy

**Trust the data. Verify the metrics. Use AI to accelerate insight generation, not replace analytical judgement.**

This project is an independent educational prototype, not a production trading analytics platform.

