# Data Dictionary Online Retail II 

- **Scope & Limitation:** This dataset does not contain COGS (cost of goods sold) or net profit columns. All summaries, charts, models, and assistant responses are based solely on **gross revenue** and **audit counts**.
- **invoice:** Transaction / invoice ID. Invoices starting with `'C'` represent cancellations.
- **stockcode:** Product / SKU code.
- **description:** Product name or description.
- **quantity:** Quantity of units (returns/cancellations audit is tracked separately).
- **invoicedate:** Date and time of the transaction.
- **price:** Unit price.
- **customer_id:** Customer identifier (may be null/missing in some rows).
- **country:** Country of the customer or order.
- **revenue:** Gross line revenue (`quantity * price` basis, excluding tax/COGS).
- **returns_audit:** Audit count of cancelled/returned entries.
