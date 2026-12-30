# Part A: Data Cleaning and Reconciliation Report

## 1. Objective

The objective of Part A was to inspect, clean, and reconcile the Online Retail II dataset while preserving transaction-level information and identifying data-quality issues that could affect subsequent analysis.

The work focused on:

- Identifying missing and inconsistent values.
- Investigating cancelled transactions and negative quantities.
- Identifying missing customer information.
- Investigating repeated transaction lines.
- Examining extreme purchasing behaviour and customers associated with multiple countries.
- Analysing Q4 sales patterns.
- Producing a cleaned transaction-level dataset and a one-row-per-customer dataset.
- Validating transaction and revenue reconciliation.

## 2. Dataset Overview

The original Excel dataset contains two worksheets:

| Worksheet | Original Records | Columns |
|---|---:|---:|
| Year 2009-2010 | 525,461 | 8 |
| Year 2010-2011 | 541,910 | 8 |
| **Total** | **1,067,371** | **8** |

The dataset contains the following columns:

- Invoice
- StockCode
- Description
- Quantity
- InvoiceDate
- Price
- Customer ID
- Country

The two worksheets cover the following date ranges:

| Worksheet | Start Date | End Date |
|---|---|---|
| Year 2009-2010 | 2009-12-01 | 2010-12-09 |
| Year 2010-2011 | 2010-12-01 | 2011-12-09 |

## 3. Initial Data Quality Assessment

An initial data-quality assessment was performed separately on both worksheets.

| Data Quality Metric | Year 2009-2010 | Year 2010-2011 |
|---|---:|---:|
| Total records | 525,461 | 541,910 |
| Missing descriptions | 2,928 | 1,454 |
| Missing Customer IDs | 107,927 | 135,080 |
| Exact duplicate records | 6,865 | 5,268 |
| Negative quantity records | 12,326 | 10,624 |
| Zero or negative price records | 3,690 | 2,517 |
| C-prefixed invoice records | 10,206 | 9,288 |

These findings indicated that the dataset required further investigation before being used for sales and customer-level analysis.

## 4. Cross-Worksheet Overlap Correction

Both worksheets contained overlapping records between 1 December 2010 and 9 December 2010.

The overlap investigation identified:

- 22,523 records in the overlapping period in each worksheet.
- 1,088 unique invoices in each worksheet.
- 22,523 matching records across the two worksheets.

The matching records were removed from the combined dataset using a comparison of transaction columns and occurrence numbers within each worksheet.

This approach retained legitimate repeated transaction lines within a worksheet while removing duplicated records caused by the overlapping period.

| Metric | Records |
|---|---:|
| Original combined records | 1,067,371 |
| Overlapping records removed | 22,523 |
| **Corrected dataset records** | **1,044,848** |

The corrected dataset was saved as:

`data/processed/online_retail_corrected.csv`

## 5. Missing Customer ID Investigation

The corrected dataset contained 235,287 records with missing Customer IDs, representing approximately 22.52% of all records.

Among valid positive sales:

| Metric | Missing Customer ID | Available Customer ID |
|---|---:|---:|
| Sales records | 228,609 | 791,045 |
| Unique invoices | 3,108 | 36,969 |
| Total quantity | 691,547 | 10,547,799 |
| Revenue | £3,102,190.740 | £17,431,551.178 |

Missing Customer IDs accounted for:

- 22.43% of valid positive sales records.
- 6.15% of valid positive sales quantity.
- 15.11% of valid positive sales revenue.

The majority of missing-ID sales revenue originated from the United Kingdom.

**Cleaning decision:** Valid positive sales with missing Customer IDs were retained in the transaction-level sales dataset to avoid losing valid revenue. However, these records were excluded from customer-level aggregation because customer-specific purchasing behaviour cannot be reliably attributed without an identifier.

## 6. Cancellation and Negative Quantity Investigation

Cancellation-prefixed invoices and negative quantities were investigated separately.

The corrected dataset contained:

| Metric | Records |
|---|---:|
| Cancellation-prefixed records | 19,165 |
| Negative quantity records | 22,557 |
| Records satisfying both conditions | 19,164 |
| Cancellation-prefixed but non-negative quantity | 1 |
| Negative quantity without cancellation prefix | 3,393 |

The 3,393 negative-quantity records without a cancellation prefix all had zero prices.

Their descriptions included terms such as:

- check
- damages
- damaged
- missing
- Unsaleable, destroyed.
- thrown away
- smashed
- given away

These descriptions suggest inventory adjustments, damaged goods, or other non-standard transactions. However, their exact business purpose cannot be established for every record.

**Cleaning decision:**

- Cancellation-prefixed records were excluded from ordinary positive-sales analysis.
- Negative-quantity records without cancellation prefixes were separately classified as negative-quantity adjustments.
- These records were retained in the non-sales dataset for audit and further investigation.

## 7. Price Anomaly Investigation

Five records contained negative prices.

All five had:

- StockCode: B
- Description: Adjust bad debt
- Quantity: 1
- Missing Customer ID
- Country: United Kingdom

These records were interpreted as accounting adjustments rather than ordinary product sales.

Zero-price records were also investigated. Such records may represent promotional items, damaged goods, or other non-standard transactions.

**Cleaning decision:** Negative-price and zero-price records were excluded from ordinary positive-sales analysis but preserved in the non-sales dataset.

## 8. Repeated Transaction Line Investigation

After correcting cross-worksheet overlap, the remaining dataset contained:

| Metric | Value |
|---|---:|
| Records involved in duplicate groups | 22,813 |
| Duplicate instances beyond first occurrence | 11,812 |
| Unique duplicate groups | 11,001 |

Selected invoices were inspected, including invoices 555524 and 530437.

Repeated product lines were observed within individual invoices. However, the dataset does not contain a unique transaction-line identifier that would allow every repeated line to be definitively classified as erroneous.

The 11,812 excess occurrences contributed approximately:

- 1.13% of total records.
- 0.31% of total quantity.
- 0.29% of total recorded line value.

**Cleaning decision:** These records were retained because the available evidence was insufficient to establish that they were incorrect. Their potential duplication remains an unresolved data-quality consideration.

## 9. Extreme Wholesale Buyers

Customer-level purchasing behaviour was investigated using valid positive sales with identified Customer IDs.

The 99th-percentile thresholds were:

| Metric | Threshold |
|---|---:|
| Total quantity | 17,491.68 |
| Total spending | £29,730.42 |

A total of 70 customers met at least one of these thresholds.

Customer 16446 was investigated because of an exceptionally large transaction.

Invoice 581483 contained:

- StockCode: 23843
- Description: PAPER CRAFT , LITTLE BIRDIE
- Quantity: 80,995
- Unit price: £2.08
- Recorded revenue: £168,469.60
- Date: 2011-12-09

The transaction consisted of a single product line.

This is an exceptional bulk purchase, but the available data does not establish whether it is a genuine wholesale transaction or a data-entry anomaly.

**Cleaning decision:** Extreme purchasing records were retained and identified for further analysis rather than automatically removed.

## 10. Customers Associated with Multiple Countries

The customer-level investigation identified 13 customers associated with more than one country.

Examples included:

- Customer 12431: Australia and Belgium.
- Customer