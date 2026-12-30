# Part B: Leak-Free Backtesting

## 1. Objective

The objective of Part B is to evaluate customer activity and churn using chronological backtesting while preventing information from the future from entering historical customer features.

Two historical cutoff dates were selected:

- 30 June 2010
- 31 March 2011

For each cutoff, customer behaviour was measured using the preceding 90 calendar days, and churn was evaluated over the following 90 calendar days.

## 2. Customer Eligibility and Activity Definition

Only identifiable customers with valid invoice dates and qualifying positive sales were included.

A qualifying positive sale satisfies:

- Customer ID is present.
- InvoiceDate is valid.
- Quantity is greater than zero.
- Price is greater than zero.

A customer is considered active at a cutoff if they have at least one qualifying purchase during the preceding 90-day historical window.

Customers with one qualifying purchase are classified as one-order customers. Customers with more than one distinct invoice are classified as repeat customers.

The `IsRepeatCustomer` feature represents this distinction.

## 3. Historical Feature Construction

Customer features were calculated exclusively from qualifying transactions in the historical 90-day window.

The features include:

| Feature | Definition |
|---|---|
| Frequency | Number of distinct invoices |
| Monetary | Total historical line revenue |
| TotalQuantity | Total quantity purchased |
| UniqueProducts | Number of distinct products purchased |
| LastPurchaseDate | Date of most recent historical purchase |
| FirstPurchaseDate | Date of earliest historical purchase |
| RecencyDays | Days since the last purchase, measured at the cutoff boundary |
| CustomerTenureDays | Days between first purchase and cutoff boundary |
| IsRepeatCustomer | Whether the customer has more than one distinct invoice |

Customer ID and cutoff date are retained for identification and evaluation, not treated as behavioural features.

## 4. Churn Target Definition

Churn is defined operationally as the absence of a qualifying positive purchase during the 90-day prediction window.

- `Churn = 1`: No qualifying positive purchase during the prediction window.
- `Churn = 0`: At least one qualifying positive purchase during the prediction window.

The prediction windows are:

| Cutoff | Prediction window |
|---|---|
| 30 June 2010 | 1 July 2010 – 28 September 2010 |
| 31 March 2011 | 1 April 2011 – 29 June 2011 |

The end boundary is exclusive in the implementation.

## 5. Leakage Prevention

The following controls were implemented:

1. Historical customer features use only transactions within the preceding 90-day window.
2. Future transactions are used only to construct the churn target.
3. The model evaluation uses chronological snapshots rather than a random customer split.
4. Customer identifiers and cutoff dates are excluded from model features.
5. Purchases potentially affected by later candidate cancellations are excluded from the historical feature construction under the implemented candidate-matching rule.

### Late-cancellation handling

Cancellation investigation identified possible line-level relationships between cancellation records and earlier positive sales.

These relationships are candidate matches, not verified transaction links. Where the implemented rule identified a potentially affected original invoice, that invoice was excluded from the relevant historical feature window when the candidate cancellation occurred after the cutoff.

This is a conservative data-handling measure. It does not establish that every candidate original invoice was genuinely cancelled.

### Limitation

Churn labels are based on qualifying positive sales observed during the future prediction window. A positive purchase that was subsequently cancelled may still count as future purchase activity under this operational definition.

Therefore, the labels should not be interpreted as fully cancellation-adjusted customer retention outcomes.

## 6. Backtesting Dataset Results

The generated dataset contains 3,717 customer-cutoff snapshots.

| Metric | 30 June 2010 | 31 March 2011 |
|---|---:|---:|
| Active customers | 1,982 | 1,735 |
| Retained customers | 1,133 | 1,007 |
| Churned customers | 849 | 728 |
| Churn rate | 42.84% | 41.96% |

The two snapshots contain 836 customers in common. Customer overlap is expected in repeated point-in-time observations and does not by itself constitute leakage.

## 7. Validation and Testing

The backtesting implementation was validated through automated tests.

The test suite checks:

- Historical features do not use future transactions.
- Candidate late-cancelled invoices are excluded under the implemented matching rule.
- Customer features match the corresponding historical transaction data.
- Prediction windows are 90 days and non-overlapping.
- Active-customer and repeat-customer definitions are applied correctly.
- Stored churn labels match an independent reconstruction from future qualifying purchase activity.
### Additional cancellation boundary validation

A dedicated automated test was added to verify the cancellation date boundaries.

For a cutoff of 30 June 2010:

- A cancellation recorded during 30 June is not classified as a late cancellation.
- A cancellation recorded on or after 1 July can qualify as a late cancellation when the candidate original purchase occurred before the cutoff boundary.
- An original purchase occurring after the cutoff cannot qualify as a historical original invoice.

The production logic and test implementation use the same calendar-day cutoff boundary.

The complete Part B test suite now contains **7 passing tests**.

### Test results

**6 tests passed.**

The independent churn-label validation checked all 3,717 customer-cutoff snapshots and found zero mismatched labels.

## 8. Conclusion

The Part B backtesting dataset was constructed using two chronological cutoff dates, 90-day historical feature windows and 90-day future prediction windows.

The implementation passed all six automated tests, including independent reconstruction of the churn labels.

The cancellation matching process remains qualified because the candidate relationships could not be verified as definitive transaction links. The operational churn definition also does not retrospectively remove purchases subsequently cancelled.

These limitations are retained explicitly when interpreting subsequent churn-model results.