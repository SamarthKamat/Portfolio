# Interview notes

## 30-second answer
"I built a model that estimates whether a loan applicant may default, using about 252,000 applications.
I compared logistic regression and random forest. They tied, so I chose logistic regression because it is easier
to explain. The app shows Low, Medium or High risk with reasons. In testing, the High group defaulted about
6 times as often as the Low group."

## Likely questions

**What is AUC?**
If I pick one defaulter and one non-defaulter at random, AUC is the chance that the model gives the defaulter
the higher risk. 0.5 is guessing and 1.0 is perfect. Mine is 0.73.

**Why not use accuracy?**
Only 8.7% default. Approving everyone would be 91.3% accurate but would catch nobody.

**What are recall and precision here?**
Recall: the High band catches 47% of all defaulters. Precision: 20% of people in the High band actually defaulted.

**So 80% of the High group would have repaid?**
Yes. That is why High should mean "check manually" and not "reject".

**How did you handle the imbalance?**
I used `class_weight="balanced"`, which makes mistakes on the rare defaulters count more.

**How did you split the data?**
60% for training, 20% for choosing the model and risk limits, and 20% for one final test.

**How did you handle missing values?**
I filled them with the median of the training data.

**Why scale the inputs?**
Loan amount is in lakhs and credit score is between 0 and 1. Scaling puts them on the same range.

**How does the app find the reasons?**
Logistic regression gives each input a weight. Weight x scaled value shows how much it raised or lowered the risk.

**Why is the raw score not shown as a probability?**
Balancing the classes pushes scores up, so they are not real probabilities. I show the actual default rate of each band.

**Why did you leave out age and gender?**
For fairness. I tested the model without age and the AUC hardly changed.

**What does Gemini do?**
It only rewrites the reasons in simple English. It does not decide the risk.

**What would you improve?**
I would add the past loan tables and check that the model is fair to different groups.

## Resume bullets
- Built a loan default model on 252K applications with scikit-learn, reaching 0.73 AUC on unseen test data.
- Grouped applicants into 3 risk bands; the High band defaulted about 6 times as often as the Low band and held 47% of all defaulters.
- Built a Streamlit app that explains each result and uses the Gemini API to write a plain-English note.
