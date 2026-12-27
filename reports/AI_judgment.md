# ZIPPTO NIGHT OWL
## AI Judgment Report

### 1. Where AI Helped

AI tools were used during the project to:
- Understand the business problem and break it into analytical tasks.
- Assist with Python data cleaning and exploratory data analysis.
- Help structure SQL queries for the 12 business questions.
- Explain statistical testing and experiment analysis.
- Support debugging and dashboard development.
- Improve documentation and business recommendations.

### 2. How AI-Generated Results Were Verified

AI-generated code and suggestions were not accepted without validation.

The following checks were performed:
- Compared raw and cleaned dataset row counts.
- Checked duplicate order IDs and test-order removal.
- Verified refund records against original orders.
- Validated timestamp conversion from UTC to IST.
- Reconciled contribution margin and store-cost allocation.
- Compared SQL results with Python analysis.
- Checked experiment assignment counts and group balance.
- Verified dashboard metrics against analytical outputs.

### 3. One Example Where AI Needed Correction

During refund analysis, an initial validation approach could make it appear that no refund records were missing without revealing repeated refund IDs.

Further checks identified 123 duplicate refund rows among 10,128 raw refund records. The analysis was corrected to distinguish duplicate refund records from unique refunds and to verify all 10,005 unique refund records.

This demonstrated why AI-generated logic must be checked against the actual data.

### 4. Human Judgment and Responsibility

Business decisions were based on validated data, financial calculations and experiment results rather than AI suggestions alone.

The final recommendation was to avoid scaling free delivery across all night orders because increased order frequency did not produce better contribution margins.

### 5. Conclusion

AI improved development speed and helped explain technical concepts. However, data validation, financial interpretation and final business decisions required independent verification.

**Project:** Zippto Night Owl – Customer & Business Analytics
