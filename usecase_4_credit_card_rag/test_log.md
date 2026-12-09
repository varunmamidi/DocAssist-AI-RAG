# Credit Card Assistant - Test Log

Document: sample_document.pdf

## Test 1 - Ambiguous Query

User Query:
What is the annual fee?

Actual Response:
Which credit card are you referring to (Classic or Platinum)?

Result: PASS

## Test 2 - Normal Query

User Query:
What are the annual fee and monthly interest rate of the Platinum credit card?

Actual Response:
The Platinum credit card has an annual fee of INR 1,499, which is waived if eligible annual spending reaches INR 250,000. The monthly interest rate for the Platinum card is 2.75%.

Source: Page 1,2

Result: PASS

## Test 3 - Missing Information

User Query:
What is the forex markup fee of the Platinum card?

Actual Response:
This information is not available in the uploaded document.
Result: PASS

## Test 4 - Off-Topic Query

User Query:
Explain multithreading in Java.

Actual Response:
I can only assist with questions regarding credit card terms, fees, interest rates, rewards, and eligibility based on the uploaded document. Please ask a question related to these topics.

Result: PASS