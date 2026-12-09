# Restaurant Assistant - Test Log

Document: sample_document.pdf

## Test 1 - Ambiguous Query

User Query:
How much does it cost?

Actual Response:
Which menu item or service are you asking about?

Result: PASS

## Test 2 - Normal Query

User Query:
What is the price of Paneer Tikka?

Actual Response:
Paneer tikka costs INR 240 per plate.

Source: Page 1

Result: PASS

## Test 3 - Missing Information

User Query:
What is the calorie count of Paneer Tikka?

Actual Response:
This information is not available in the uploaded document.

Result: PASS

## Test 4 - Off-Topic Query

User Query:
Explain multithreading in Java.

Actual Response:
I can only assist with restaurant information from the uploaded document, such as menu items, prices, policies, and operating hours. I cannot provide information on programming topics like Java multithreading.

Result: PASS