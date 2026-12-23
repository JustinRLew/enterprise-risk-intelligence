# Risk intelligence architecture

The platform keeps three decisions separate. The business supplies residual risk inputs. A transparent rule set places each record in a review queue. An independent reviewer decides what to challenge and records a rationale.

## Data flow

```mermaid
flowchart TD
  A["Risk assessments"] --> V["Validate and join by risk ID"]
  K["Monthly KRI readings"] --> V
  F["Finding dates and severity"] --> V
  V --> S["Six month-end snapshots"]
  S --> X["Threshold and exception checks"]
  V --> M["Residual risk matrix"]
  X --> P["Review priority"]
  M --> P
  P --> Q["Questions with evidence IDs"]
  Q --> L["Optional local selector"]
  L --> R["Validate proposed question ID"]
  Q --> B["Portfolio JSON"]
  R --> B
  B --> D["Browser review"]
  D --> H["Review history export"]
  D --> C["Committee brief"]
```

## Input contract

Use the sample CSV headers exactly, including column order. Each assessment represents the record in force at the requested reporting cutoff. Use a separate snapshot for each historical reporting period. A later assessment cannot reconstruct an earlier management rating.

| File | Key | Requirements |
| --- | --- | --- |
| [assessments.csv](https://justinrlew.github.io/enterprise-risk-intelligence/assessments.csv) | id | Unique R plus digits. One owner, domain, risk, residual likelihood and impact from 1 to 5, and one indicator definition per risk. |
| [readings.csv](https://justinrlew.github.io/enterprise-risk-intelligence/readings.csv) | risk_id + month | YYYY-MM. Finite values. Percentages use a 0 to 100 scale. A missing row represents a missing reading. |
| [findings.csv](https://justinrlew.github.io/enterprise-risk-intelligence/findings.csv) | id | Unique F plus digits, known risk ID, severity Low, Medium or High, ISO opening and due dates, optional closure date. |

The engine rejects duplicate keys, unknown relationships, invalid date order and thresholds that contradict the direction of harm. It assumes each finding has one open interval. Reopenings need distinct finding records.

## Scoring and priority

Residual score equals management's likelihood times impact. The rating bands are Low (1–4), Moderate (5–9), High (10–15) and Critical (16–25). They are illustrative categories. Multiplying ordinal inputs gives a ranking convention, not a financial expected loss.

For an **up** indicator, a value at or above the breach threshold is a breach. For a **down** indicator, a value at or below the breach threshold is a breach. The warning threshold is inclusive. Two consecutive strictly adverse changes across three available months trigger a trend question. A missing current measurement is explicitly marked Missing.

A finding is open at month-end if it opened by that date and did not close on or before it. It is overdue only after its due date. Future closures are suppressed. Backlog growth compares the latest count with two month-ends earlier. A higher count alone does not establish that controls failed.

The first matching priority wins. Individual signals remain visible even when another rule has higher priority.

| Priority | Trigger |
| --- | --- |
| Challenge | Low or Moderate residual rating with a breach or an overdue High finding |
| Escalate | Other breach, any other overdue finding or Critical residual rating |
| Verify | Missing current measurement without a higher-priority condition |
| Monitor | Other open questions, including adverse trend, backlog growth, warning or High rating |
| Routine | No rule triggered |

Within a priority the engine sorts by overdue count, residual score and risk ID. The dashboard's rating challenge count measures rule triggers. The reviewer action count measures actual logged decisions. One does not substitute for the other.

## Review lifecycle

```mermaid
stateDiagram-v2
  [*] --> Unreviewed
  Unreviewed --> Raised
  Unreviewed --> Escalated
  Unreviewed --> NoChallenge
  Raised --> ResponseReceived
  Raised --> Escalated
  Escalated --> ResponseReceived
  ResponseReceived --> Closed
  ResponseReceived --> Raised
  ResponseReceived --> Escalated
  Closed --> Raised
  NoChallenge --> Raised
```

The reviewer records an ID and rationale for each transition. A closed challenge leaves the original rating and underlying findings intact. The committee brief reflects the current domain filter and includes non-routine risks. The JSON export captures the full portfolio and session history. Opening a new portfolio resets history. The portfolio fingerprint identifies the generated snapshot, not the identity of its author.

## AI and deployment boundaries

The engine generates a fixed set of evidence-linked questions. The optional local selector receives the rating, indicator status and question records when at least two questions exist. It may recommend one existing ID. The engine ignores unknown IDs and falls back to the rules if the request fails. No model writes findings, ratings or review events. Model selection quality has not been evaluated.

The public build generates fictional files in CI. GitHub Pages serves static assets. The browser reads a custom portfolio in memory and trusts the supplied scores. Rebuild from CSV for independent verification. This prototype has no authenticated users, durable shared review queue, immutable audit trail or outbound notifications. Use synthetic records only.

A real rollout would require governed source connectors, approved thresholds and independent validation, access controls, historical assessment versions, controlled model hosting, evidence retention and documented escalation authority.
