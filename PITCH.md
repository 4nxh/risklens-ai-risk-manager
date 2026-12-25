# Razorpay AI Buildathon: form text and pitch script

Track: AI Risk Manager
Availability answer: Yes, September in Bangalore for 6 months.

## Project title (form field)

RiskLens: Explainable Merchant Risk Scoring for Payment Onboarding

## Objectives and what it solves (form field, paste as is)

RiskLens scores merchant onboarding and transaction cases from 0 to 100 and
routes each case to approve, review, or reject. The problem it solves is that
fraudulent merchants rarely show one big red flag. The warning signs are small
and spread out: document details that do not match the application, a new
account suddenly doing high volume, amounts far above the usual ticket size,
repeated chargebacks, one device shared by many accounts, and location
mismatches. Checking every case by hand is slow, and rejecting too much hurts
genuine merchants.

My system combines these signals into one score where every point is
explained in plain words. Clear cases are approved automatically, high risk
cases are rejected, and the doubtful middle band goes to a human reviewer with
the reasons attached. I tested it on 600 synthetic labelled cases. It flagged
82 percent of the fraud, with 58 percent precision, and routed 444 cases to
approve, 124 to review, and 32 to reject. All data is synthetic, and the
dashboard shows the confusion matrix openly, including the misses and false
alarms. This builds on my earlier project VERA, which screens identity
documents with OCR and tamper checks. RiskLens takes the same match checking
and risk explanation idea into payments, with new code written for this track.

## Challenges and obstacles, and how I solved them (form field, paste as is)

The first challenge was making the evaluation honest. My first synthetic
dataset was too easy, and the score looked almost perfect, which is not how
fraud behaves. I rebuilt the data so fraud and genuine cases overlap: some
fraud looks ordinary, and some genuine merchants trip signals during a sale
rush or a document upload mistake. The numbers became realistic, and the weak
side, precision, is now visible instead of hidden.

The second challenge was explainability. A single score is not useful to a
risk team if nobody can say why a merchant was rejected. So every rule in my
engine adds named points with a plain English reason, and a test checks that
the listed signals always add up to the final score.

The third challenge was the threshold trade. Catching more fraud means more
false alarms and a bigger review queue. I solved this with three routes
instead of two: approve below 35, human review from 35 to 69, reject at 70
and above. The doubtful cases get human judgement with the reasons attached,
instead of an automatic yes or no.

The fourth challenge was keeping the stack simple enough to explain and run
anywhere. The whole project is Python standard library plus plain HTML, CSS
and JavaScript. There is nothing to install. One command starts it.

## GitHub repository (form field)

Fill this after the repository is created and pushed. Suggested repository
name: risklens-ai-risk-manager

## Pitch video (form field)

Record the 5 minute video using the script below, upload it to Google Drive,
set sharing to anyone with the link, and paste that link in the form.

## 5 minute pitch script

Read it in your own pace. Screen share the dashboard while you speak. Total
speaking time is about 4 minutes 30 seconds, which leaves room for pauses.

[0:00, face on camera]
Hi, I am Ansh Dubey. I am a B.Tech Computer Science student at Noida
International University, and I build AI and machine learning projects. For
the AI Risk Manager track, I built RiskLens, an explainable merchant risk
scoring system.

[0:25, show the dashboard top]
Here is the problem. When a payment company onboards merchants, a small share
of them are fraudulent. They rarely show one big red flag. The signs are
small. Document details that do not match. A brand new account suddenly doing
high volume. Amounts far above the usual ticket size. Repeated chargebacks.
One device shared by many accounts.

[1:00, point at routing section]
RiskLens combines these signals into one score from 0 to 100. Below 35, the
case is approved. From 35 to 69, it goes to a human reviewer. At 70 and
above, it is rejected. The important part is that every point is explained.
If a merchant is rejected, the reviewer sees exactly which signals fired and
how many points each one added.

[1:45, scroll to highest risk cases]
These are the highest risk cases from my synthetic dataset. You can see the
score, the decision, and the top signals for each case, like document
mismatch plus 22, repeated chargebacks plus 20. All the data here is
synthetic. I generated 600 labelled cases, 111 fraud and 489 genuine, and I
made the two groups overlap on purpose, because real fraud often looks
ordinary.

[2:40, show evaluation section]
Now the honest part, the results. The system flagged 82 percent of the fraud.
Precision is 58 percent, which means some genuine merchants also got flagged.
Out of 600 cases, 444 were approved, 124 went to review, and 32 were
rejected. I am showing the confusion matrix openly, including the 20 fraud
cases it missed and the 65 false alarms. My first dataset was too easy and
the results looked almost perfect, so I rebuilt it to be harder and more
realistic. I would rather show true numbers than pretty numbers.

[3:40, use the try one case form]
Let me score one case live. A five day old account, 28 transactions in an
hour, amount nine times the usual ticket, three chargebacks, document
mismatch, location mismatch. The score comes out high, the decision is
reject, and every reason is listed. If I change the inputs to a normal
merchant, the score drops and the case is approved.

[4:25, face on camera]
This project builds on my earlier work, VERA, which screens identity
documents with OCR and tamper checks. RiskLens takes the same idea into
payments. The next steps are clear to me: tune the weights on real labelled
outcomes, connect real document verification, and add a reviewer feedback
loop so human decisions improve the thresholds. I can do September in
Bangalore for six months, and I would love to build this further with the
Razorpay team. Thank you.

## Recording checklist for Ansh

- Record in one take if possible. Small mistakes are fine. Do not read like a
  robot. Speak the way you normally explain your projects.
- Start with your face on camera, then share the dashboard screen, then come
  back to your face at the end.
- Before recording, start the app with python3 app.py and open
  http://localhost:8000 so the dashboard is ready.
- During the live scoring part, actually click the Score this case button on
  screen. Then change two or three inputs to normal values and score again.
- Keep it under 5 minutes. Aim for about 4 minutes 30 seconds.
- Upload to Google Drive, set sharing to anyone with the link, and open the
  link in a private window to confirm it plays without sign in.
- Say clearly in the video that all data is synthetic. The script already
  covers this.
