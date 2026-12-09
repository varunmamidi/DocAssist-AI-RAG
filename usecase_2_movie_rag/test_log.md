# Movie Ticket Assistant - Test Log

Document: sample_document.pdf

## Test 1 - Ambiguous Query

User Query:
Can I change it?

Actual Response:
Could you please specify what you would like to change? For example, are you asking about changing your seat, cancelling a ticket, or modifying a booking?

Result: PASS

## Test 2 - Normal Query

User Query:
What is the cancellation policy for standard movie tickets?

Actual Response:
Standard tickets can be cancelled at least 4 hours before the show. The refund is 75% of the ticket base price, and convenience fees are non-refundable.

Source: Page 2

Result: PASS

## Test 3 - Missing Information

User Query:
What are tomorrow's movie showtimes?

Actual Response:
This information is not available in the uploaded document.

Result: PASS

## Test 4 - Off-Topic Query

User Query:
Explain photosynthesis.

Actual Response:
I can only assist with movie ticket booking and cinema policies. Please ask a question related to ticketing, cancellations, seating, or offers.

Result: PASS