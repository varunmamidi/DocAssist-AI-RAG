# IT Helpdesk Assistant - Test Log

Document: sample_document.pdf

## Test 1 - Ambiguous Query

User Query:
It is not working. Can you fix it?

Actual Response:
To assist you, please specify which service or application is not working (e.g., VPN, password reset, software installation) and provide any relevant error codes or messages.

Result: PASS

## Test 2 - Normal Query

User Query:
What is the minimum password length?

Actual Response:
The minimum password length is 14 characters.

Source: Page 2

Result: PASS

## Test 3 - Missing Information

User Query:
What is the corporate Wi-Fi speed?

Actual Response:
This information is not available in the uploaded document.

Result: PASS

## Test 4 - Off-Topic Query

User Query:
Explain multithreading in Java.

Actual Response:
I can only assist with IT support information contained in the uploaded document, such as VPN connectivity, login issues, password resets, and software installation policies. I cannot provide general programming explanations.

Result: PASS