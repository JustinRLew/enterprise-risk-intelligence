# Enterprise Risk Intelligence Platform

**Two teams rated their risk Low. Why challenge only one?** Privileged access and customer complaints both score 4 out of 25. The access team has breached its review threshold and missed two remediation deadlines. The complaints team reduced its late cases from 8% to 3% and has no open findings.

I built Oversight Desk to help a second-line reviewer decide where to investigate, trace each concern to supporting records and prepare a risk committee discussion. Management's assessment stays visible alongside the independent review.

[**Open the interactive dashboard**](https://justinrlew.github.io/enterprise-risk-intelligence/) · [Watch the 36-second walkthrough](https://justinrlew.github.io/enterprise-risk-intelligence/walkthrough.mp4) · [Architecture and scoring rules](DESIGN.md)

[![June risk portfolio showing a low privileged access rating and a 12% overdue review rate](https://justinrlew.github.io/enterprise-risk-intelligence/overview.png)](https://justinrlew.github.io/enterprise-risk-intelligence/)

## June 2026 committee case

The fictional portfolio covers **eight risks across four domains**. Three key risk indicators (KRIs) breached their thresholds. Three findings were overdue. Two assessments met the criteria for a rating challenge.

| Evidence | What the reviewer sees |
| --- | --- |
| Assessment R01 | Identity operations reported likelihood 2 and impact 2, producing a Low residual rating. |
| Reading R01/2026-06 | Overdue privileged access reviews rose from 5% in April to 12% in June, above the 8% breach threshold. |
| Findings F101 and F102 | Two High findings missed their April 30 and June 15 deadlines. |
| Finding F103 | The incomplete service account inventory raised the open count to three. Its July deadline has not yet passed. |

**What evidence supports retaining the Low rating while overdue reviews are rising, and what interim controls cover the two late actions?**

## Explore the decision

1. Open **Privileged access** and expand **Growing backlog**. Trace the monthly counts and finding IDs.
2. Select **Record review**, choose **Challenge raised** and save a fictional rationale. Management's rating remains unchanged.
3. Open **Committee brief** to inspect the accountable teams and outstanding questions. Download the filtered brief or export the full review record.
4. Filter to **Third party** and select **Supplier assurance**. A lower completion rate is worse, so 89% triggers a warning against the 95% target.
5. Return to **All domains**. Select the matrix cell for likelihood 2 and impact 2 to compare R01 with customer complaints (R05).

![Evidence-linked review questions and open findings for privileged access](https://justinrlew.github.io/enterprise-risk-intelligence/challenge.png)

## Reproduce the assessment

Python 3.11 or later is sufficient for the scoring engine and tests. The sample generator writes three CSVs in the sample directory. Run it from a clean checkout.

```bash
git clone https://github.com/JustinRLew/enterprise-risk-intelligence.git
cd enterprise-risk-intelligence
python sample.py
python risk.py sample --month 2026-06 --out portfolio.json
python -m unittest -v
```

Choose **Open portfolio** in the dashboard and select the generated JSON. Files are read in the browser. Use fictional data only. Export before refreshing because the public site has no persistent review database.

[Assessment register](https://justinrlew.github.io/enterprise-risk-intelligence/assessments.csv) · [Monthly readings](https://justinrlew.github.io/enterprise-risk-intelligence/readings.csv) · [Control findings](https://justinrlew.github.io/enterprise-risk-intelligence/findings.csv) · [Generated portfolio](https://justinrlew.github.io/enterprise-risk-intelligence/portfolio.json)

## Engineering decisions

- **Date-aware reconciliation.** Reconstruct open and overdue findings at each month-end. A later closure cannot erase what was overdue in May.
- **Transparent prioritization.** Risk ratings come from management inputs. Threshold breaches, missing readings, adverse trends and remediation delays determine the independent review queue.
- **Bounded AI assistance.** The Python engine drafts questions from evidence-linked templates. An optional local model can suggest which existing question to discuss first. It cannot change the score or take action. The public example uses rules only.
- **Human accountability.** The reviewer records a rationale and follows a challenge through response and closure. The application never sends a challenge or closes a source finding.

To try local question selection with an installed Ollama model, replace the tag with your own local model.

```bash
python risk.py sample --model llama3.2 --out assisted.json
```

The adapter uses the loopback chat endpoint on port 11434. Verify local runtime settings before use. Automated tests simulate responses and outages. Live model quality has not been assessed.

## Implementation guide

[Scoring engine](risk.py) · [Sample generator](sample.py) · [Browser application](dashboard.js) · [Tests](test_risk.py) · [Browser checks](demo.py) · [Deployment history](https://github.com/JustinRLew/enterprise-risk-intelligence/actions)

This is a portfolio prototype with illustrative thresholds and self-reported reviewer IDs. The [design notes](DESIGN.md) describe input validation, the priority rules, two architecture diagrams and what would need to change before using real records.
