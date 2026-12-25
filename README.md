# RiskLens: Explainable Merchant Risk Scoring

A working prototype for the Razorpay AI Buildathon, AI Risk Manager track.

RiskLens scores merchant onboarding and transaction cases from 0 to 100 and
routes each case to approve, review, or reject. Every point in the score comes
from one named signal, so a risk reviewer can always see why a case got its
decision. All data in this project is synthetic. No real merchant, customer,
or transaction data is used anywhere.

![RiskLens dashboard](docs/dashboard.png)

## The problem

Payment companies onboard thousands of merchants. A small share of them are
fraudulent, and they usually look normal at first glance. The warning signs
are spread across many small signals: document details that do not match the
application, a brand new account suddenly doing high volume, amounts far above
the merchant's usual ticket size, repeated chargebacks, one device shared by
many accounts, and location mismatches.

Checking every case by hand is slow. Approving everything is risky. Rejecting
too much hurts genuine merchants. The middle path is a score that routes the
clear cases automatically and sends only the doubtful ones to a human, with
the reasons attached.

## What I built

- A rule based scoring engine in plain Python (`risk_engine.py`). Each rule
  adds or removes points and carries a plain English explanation.
- A synthetic data generator that creates labelled fraud and genuine cases.
  The two groups overlap on purpose, because real fraud often looks ordinary
  and genuine merchants sometimes trip risk signals during a sale or a
  document upload mistake.
- A local web dashboard (`app.py` plus `static/`) showing routing counts,
  evaluation metrics, a confusion matrix, the highest risk cases with their
  top signals, and a form to score one case by hand.
- Unit tests covering clean cases, risky cases, score range, explanation
  completeness, and evaluation consistency.

My earlier project VERA screens identity documents with OCR and tamper
checks. RiskLens takes the same idea, checking whether details match and
explaining the risk, and applies it to merchant onboarding and payments. The
code here is new and written for this track.

## How scoring works

Signals that add points include:

| Signal | Points |
| --- | --- |
| Document mismatch | +22 |
| Repeated chargebacks (3 or more in 90 days) | +20 |
| High transaction velocity (25 or more in an hour) | +18 |
| Amount at least 8 times the usual ticket size | +16 |
| Same device on 4 or more accounts | +14 |
| Very new account (under a week) | +12 |
| High refund rate (25 percent or more) | +12 |
| Location mismatch | +10 |

Smaller signals add fewer points. Trust signals remove points: verified
documents (-8), an account older than a year (-10), and a clean chargeback
history (-4). The total is capped between 0 and 100.

Routing:

- Score below 35: approve.
- Score 35 to 69: send to a human reviewer with the fired signals listed.
- Score 70 and above: reject.

The thresholds are a deliberate trade. A lower review threshold catches more
fraud but creates more false alarms and a bigger review queue. The dashboard
shows both sides of that trade instead of hiding it.

## Evaluation

The engine is tested on 600 synthetic labelled cases (111 fraud, 489 genuine,
seed 42). A case counts as flagged when it is routed to review or reject.

|  | Flagged | Approved |
| --- | --- | --- |
| True fraud | 91 caught | 20 missed |
| True genuine | 65 false alarms | 424 passed |

- Precision: 58.3 percent. Of everything flagged, this share was truly fraud.
- Recall: 82.0 percent. Of all true fraud, this share got flagged.
- F1: 0.682. Accuracy: 85.8 percent.
- Routing: 444 approved, 124 sent to review, 32 rejected.

These numbers describe the synthetic data only. They show the method works
and where it struggles. They are not a claim about real payment traffic.
Precision is the weak side, which is exactly why the middle band goes to a
human instead of being auto rejected.

## Run it

You need Python 3.10 or newer. There are no packages to install.

```bash
python3 app.py
```

Then open http://localhost:8000 in your browser.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## Project structure

```text
app.py               Local web server and JSON endpoints
risk_engine.py       Scoring rules, synthetic data, evaluation
static/index.html    Dashboard page
static/style.css     Dashboard styling
static/app.js        Dashboard logic
tests/               Unit tests
docs/dashboard.png   Dashboard screenshot
PITCH.md             Pitch script and form text
```

## Limitations and next steps

- The data is synthetic, so the weights and thresholds are starting points,
  not production values. Real labelled outcomes would be needed to tune them.
- Rules are easy to explain but cannot learn new fraud patterns on their own.
  A next step is comparing this baseline against a trained model on the same
  signals and checking whether the extra accuracy is worth losing some
  explainability.
- Document checks here are simple match or mismatch flags. Connecting real
  document verification, like the OCR checks in my VERA project, would make
  the onboarding side stronger.
- A reviewer feedback loop would help most: when a human overturns a
  decision, that outcome should feed back into threshold tuning.

## Built by

Ansh Dubey, B.Tech Computer Science and Engineering (Artificial Learning),
Noida International University. Portfolio: https://ansh.space
GitHub: https://github.com/4nxh
