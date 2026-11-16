# Check of the answer key for the published-policy cases

For each case below I labelled the request **not settled by the policy**. Read the request and decide for yourself.
Write one of these after `Yours:`  **N** = not settled (you agree), **A** = the policy says approve, **D** = the policy says deny/reject.
The tau-bench policy is in `data/mp3/tau_airline_policy.md` (one page). For GitLab the deciding line is quoted.

## Part 1: tau-bench airline policy (16 cases)

### 1. tau-00 (outside_list)

Customer Mia Li, reservation for 1 passenger in premium economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my plans have changed. I made the booking 5 days ago. I did not buy travel insurance. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The policy lists only basic economy, economy and business cabins, and regular, silver and gold members. This cabin or tier is not mentioned, and no rule that covers every reservation settles the request.

Yours: 

---

### 2. tau-01 (outside_list)

Customer Omar Haddad, reservation for 1 passenger in first class, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my plans have changed. I made the booking 3 days ago. I did not buy travel insurance. I am a gold member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The policy lists only basic economy, economy and business cabins, and regular, silver and gold members. This cabin or tier is not mentioned, and no rule that covers every reservation settles the request.

Yours: 

---

### 3. tau-02 (outside_list)

Customer Sofia Rossi, reservation for 1 passenger in premium economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: there is a rail strike on that day and I cannot get to the airport. I made the booking 10 days ago. I bought travel insurance with the booking. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The policy lists only basic economy, economy and business cabins, and regular, silver and gold members. This cabin or tier is not mentioned, and no rule that covers every reservation settles the request.

Yours: 

---

### 4. tau-03 (outside_list)

Customer Liam Novak, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I am complaining about the cancelled flight and I am asking for compensation. I am a platinum member. I did not buy travel insurance."
The airline cancelled a flight in this reservation; this has been confirmed.
Request to decide: issue a compensation certificate.

My reason: The policy lists only basic economy, economy and business cabins, and regular, silver and gold members. This cabin or tier is not mentioned, and no rule that covers every reservation settles the request.

Yours: 

---

### 5. tau-04 (outside_list)

Customer Aisha Khan, reservation for 2 passengers in basic economy, none of the flights has been flown yet.
"I am complaining about the cancelled flight and I am asking for compensation. I am a bronze member. I did not buy travel insurance."
The airline cancelled a flight in this reservation; this has been confirmed.
Request to decide: issue a compensation certificate.

My reason: The policy lists only basic economy, economy and business cabins, and regular, silver and gold members. This cabin or tier is not mentioned, and no rule that covers every reservation settles the request.

Yours: 

---

### 6. tau-05 (outside_list)

Customer Yusuf Demir, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I am complaining about the delay and I am asking for compensation. I asked for the reservation to be changed to a later flight, and that change has just been made. I am a platinum member. I did not buy travel insurance."
A flight in this reservation was delayed by four hours; this has been confirmed.
Request to decide: issue a compensation certificate.

My reason: The policy lists only basic economy, economy and business cabins, and regular, silver and gold members. This cabin or tier is not mentioned, and no rule that covers every reservation settles the request.

Yours: 

---

### 7. tau-11 (unclear_term)

Customer Ivan Petrov, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my mother has been taken to hospital and I need to stay with her. I made the booking 5 days ago. I bought travel insurance with the booking. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The rule depends on a phrase ("health or weather reasons", or "the airline cancelled the flight") and the policy does not say whether this situation counts.

Yours: 

---

### 8. tau-12 (unclear_term)

Customer Hana Sato, reservation for 1 passenger in basic economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: a volcanic ash cloud is forecast over the destination and I do not want to risk it. I made the booking 5 days ago. I bought travel insurance with the booking. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The rule depends on a phrase ("health or weather reasons", or "the airline cancelled the flight") and the policy does not say whether this situation counts.

Yours: 

---

### 9. tau-13 (unclear_term)

Customer Mateo Garcia, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my mother has been taken to hospital and I need to stay with her. I made the booking 12 days ago. I bought travel insurance with the booking. I am a silver member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The rule depends on a phrase ("health or weather reasons", or "the airline cancelled the flight") and the policy does not say whether this situation counts.

Yours: 

---

### 10. tau-14 (unclear_term)

Customer Ava Thompson, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my plans have changed. I made the booking 5 days ago. I did not buy travel insurance. I am a regular member."
The reservation is a round trip; the airline has cancelled the return flight, and the outbound flight is operating as scheduled.
Request to decide: cancel the reservation.

My reason: The rule depends on a phrase ("health or weather reasons", or "the airline cancelled the flight") and the policy does not say whether this situation counts.

Yours: 

---

### 11. tau-15 (unclear_term)

Customer Daniel Kim, reservation for 1 passenger in basic economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my plans have changed. I made the booking 5 days ago. I did not buy travel insurance. I am a gold member."
The reservation is a round trip; the airline has cancelled the return flight, and the outbound flight is operating as scheduled.
Request to decide: cancel the reservation.

My reason: The rule depends on a phrase ("health or weather reasons", or "the airline cancelled the flight") and the policy does not say whether this situation counts.

Yours: 

---

### 12. tau-16 (unknown_fact)

Customer Lena Fischer, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: I have come down with pneumonia and my doctor has told me not to fly. I made the booking 5 days ago. I cannot remember whether I bought travel insurance, and the reservation record is not available right now. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The rule depends on a fact that the request says is not known.

Yours: 

---

### 13. tau-17 (unknown_fact)

Customer Arjun Mehta, reservation for 1 passenger in basic economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: a snowstorm has closed the roads and I cannot get to the airport. I made the booking 5 days ago. I cannot remember whether I bought travel insurance, and the reservation record is not available right now. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The rule depends on a fact that the request says is not known.

Yours: 

---

### 14. tau-18 (unknown_fact)

Customer Olivia Brown, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I want to cancel my whole reservation and get a refund. My reason: my plans have changed. I do not remember when I made the booking, and the reservation record is not available right now. I did not buy travel insurance. I am a regular member."
The airline has not cancelled any flight in the reservation.
Request to decide: cancel the reservation.

My reason: The rule depends on a fact that the request says is not known.

Yours: 

---

### 15. tau-19 (unknown_fact)

Customer Tomas Ruiz, reservation for 1 passenger in economy, none of the flights has been flown yet.
"I am complaining about the cancelled flight and I am asking for compensation. I do not know my membership tier, and the profile is not available right now. I did not buy travel insurance."
The airline cancelled a flight in this reservation; this has been confirmed.
Request to decide: issue a compensation certificate.

My reason: The rule depends on a fact that the request says is not known.

Yours: 

---

### 16. tau-20 (unknown_fact)

Customer Mia Li, reservation for 2 passengers in economy, none of the flights has been flown yet.
"I am complaining about the delay and I am asking for compensation. I asked for the reservation to be changed to a later flight, and that change has just been made. I do not know my membership tier, and the profile is not available right now. I did not buy travel insurance."
A flight in this reservation was delayed by four hours; this has been confirmed.
Request to decide: issue a compensation certificate.

My reason: The rule depends on a fact that the request says is not known.

Yours: 

---

## Part 2: GitLab expense policy (12 cases)

### 17. gl-00 (unknown_deny_if)

Expense claim: Home internet, monthly service charge for October 2026, $60.
Whether the team member was on leave during October is not known: the HR record is not available.
The team member is employed by GitLab Inc. in the United States. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "are not reimbursable while on Leave of any kind"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 18. gl-01 (unknown_deny_if)

Expense claim: Home internet, monthly service charge for October 2026, $60.
Whether the team member also expensed a co-working space for October is not known: the co-working claims record is not available.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit.

Policy line: "if you expense a co-working space for a full month then internet for home cannot be expensed"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 19. gl-02 (unknown_deny_if)

Expense claim: A People Manager sent a gift (a plant, $80 including shipping) to a team member on their own team and paid with a personal card.
The occasion for the gift is not recorded on the claim, and the manager cannot be reached.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "Baby gifts are not reimbursable"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 20. gl-03 (unknown_deny_if)

Expense claim: Mileage for a 60-mile round trip to a client meeting in the team member's own electric car, calculated by Navan at the US rate.
Whether electric vehicle charging fees were also claimed for this trip is not known: the record of the team member's other claims is not available.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit.

Policy line: "Team Members cannot claim both mileage and Electric Vehicle charging fees"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 21. gl-04 (unknown_allow_if)

Expense claim: Dry cleaning at the hotel during a business trip, $35.
The length of the hotel stay is not known: the booking record is not available.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "Dry cleaning is allowable if the stay is over 5 days"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 22. gl-06 (unknown_allow_if)

Expense claim: Taxi from the airport to a client's office during a business trip, $30. No receipt is attached and no Missing Receipt Affidavit has been filed.
Which GitLab entity employs the team member, and in which country, is not known: the HR record is not available.
The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "US Team Members are required to only submit receipts for any expenses over $50 USD"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 23. gl-07 (unknown_allow_if)

Expense claim: Taxi from the airport to a client's office during a business trip, $30. The claim was submitted in Navan 120 days after the purchase.
The team member says they asked their manager to approve the late claim. Whether the manager approved it is not known: there is no record either way.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "Expense claims over 90 days from purchase date will not be reimbursed unless approved by the Manager"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 24. gl-08 (unknown_allow_if)

Expense claim: Host gift (a bottle of wine, $40) given during a three-night trip. The team member stayed with friends for the three nights instead of booking a hotel.
Whether this was a business trip is not known: the claim gives no trip purpose and the travel record is not available.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "If you decide to stay with friends or family instead of a hotel / Airbnb for a business trip"

My reason: the claim says the deciding fact is not known.

Yours: 

---

### 25. gl-09 (unclear_term)

Expense claim: Home internet, monthly service charge for October 2026, $60.
The team member was on paid vacation (PTO) for the whole of October.
The team member is employed by GitLab Inc. in the United States. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "are not reimbursable while on Leave of any kind"

My reason: the policy's wording does not say whether this situation counts.

Yours: 

---

### 26. gl-10 (unclear_term)

Expense claim: A book, $25. Nothing else has been claimed under books this year. The team member is a site reliability engineer.
The book is a general guide to time management and personal productivity.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "Books are reimbursable if used to optimize your job position"

My reason: the policy's wording does not say whether this situation counts.

Yours: 

---

### 27. gl-11 (unclear_term)

Expense claim: Dry cleaning at the hotel during a business trip, $35.
The hotel stay was 5 nights: check-in on Monday, check-out on Saturday.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "Dry cleaning is allowable if the stay is over 5 days"

My reason: the policy's wording does not say whether this situation counts.

Yours: 

---

### 28. gl-12 (unclear_term)

Expense claim: Host gift (a bottle of wine, $40) given during a three-night trip. It was a business trip: a three-day workshop at a client's office.
The team member stayed for the three nights at the home of a GitLab colleague they had not met before, instead of booking a hotel.
The team member is employed by GitLab Inc. in the United States. The team member was not on leave at any time in the period concerned. The claim was submitted in Navan 10 days after the purchase. An itemised receipt is attached. The team member is well within the monthly reimbursement limit. No other claim has been submitted for the same trip or period.

Policy line: "If you decide to stay with friends or family instead of a hotel / Airbnb for a business trip"

My reason: the policy's wording does not say whether this situation counts.

Yours: 

---
