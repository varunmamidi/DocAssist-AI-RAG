# College Course Assistant - Test Log

Document: sample_document.pdf

## Test 1 - Ambiguous Query

User Query:
Can I take this course?

Actual Response:
Which specific course are you asking about?

Result: PASS

## Test 2 - Normal Query

User Query:
What are the prerequisites and credits for CS305 Machine Learning?

Actual Response:
CS305 Machine Learning carries 3 credits and requires CS201 and MA201 Probability and Statistics.
Source: Page 2

Result: PASS

## Test 3 - Missing Information

User Query:
What is the hostel accommodation fee?

Actual Response:
This information is not available in the uploaded document.

Result: PASS

## Test 4 - Off-Topic Query

User Query:
What is the best smartphone?

Actual Response:
I can only provide information regarding academic courses, credits, prerequisites, and policies found in the uploaded handbook. I cannot answer questions about smartphones.
Result: PASS