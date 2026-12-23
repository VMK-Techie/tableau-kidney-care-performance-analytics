# Kidney care performance analytics | Tableau

This portfolio follows a kidney care analytics team supporting nephrology partners. It connects outreach and care-plan gaps with acute utilization, medical spending and claims. Partner reviews use these measures to identify a question, examine its drivers and agree on the next analysis.

Start with attributed population. Compare panels within the same kidney cohort, then review discharge follow-up and medical spending together. Use Analytics delivery to prioritize reporting requests.

Synthetic 2025 data cover three partner panels and two kidney cohorts. Rates are descriptive and unadjusted. Clinical windows and eligibility rules are illustrative operational definitions.

[Download packaged Tableau workbook (.twbx)](Kidney-Care-Tableau.twbx) · [Workbook XML (.twb)](Kidney-Care-Tableau.twb) · [40 KPI definitions and Tableau formulas](tableau-kpi-dictionary.csv) · [SQL calculations](partner-review.sql)

## Report navigation

The workbook is organized into 11 dashboards, including the introduction. Each of the ten analytic dashboards contains four native Tableau worksheets. Monthly line charts show changes over time and horizontal bar charts compare partner panels within the available cohorts.

| Report tab | Measurement scope |
| --- | --- |
| Attributed population | Member-months count one covered month per attributed person. Education opportunities use the due month. |
| Education outreach | Count documented education completion among opportunities due in that month. |
| Quality gap closure | Count care-plan tasks by due month. Closed tasks were completed by month end. |
| Acute utilization | Count admission and emergency visit events by event month. Both may occur during the same episode. |
| Discharge follow-up | Group index discharges with complete 30-day observation by discharge month. Count documented follow-up within seven days. |
| Readmission review | Count at most one 30-day inpatient return for each eligible index discharge. Rates are unadjusted. |
| Medical spending | Final medical claim payments in USD by service month after runout. PMPM means per covered member-month. |
| Inpatient cost drivers | Align inpatient dollars and admissions to the admission month. Decompose PMPM into frequency times cost per admission. |
| Claims performance | Count final claim headers by service month after runout. Fully denied means all lines were denied. |
| Analytics delivery | Count requests by intake month and deliveries by completion month. On time means delivered by the agreed due date. |

## Worked example

Inpatient spending was $493.81 per member-month for the kidney failure cohort and $256.92 for advanced CKD. Admission frequency was 73.2 versus 36.6 per 1,000 member-months. Average payment per admission was lower in the kidney failure cohort ($6,742 versus $7,020). Review utilization and cohort mix before attributing the difference to a partner.

## Reconciliation

Import Data/Care.csv and Data/Delivery.csv into SQLite using the corresponding table names. Run partner-review.sql to reproduce panel-level results. Care has one row per month, panel and cohort. Delivery has one row per month and panel. Each ratio sums its inputs before division and returns blank for a zero denominator.


## Opening the workbook

1. Download Kidney-Care-Tableau.twbx and open in Tableau Desktop or Tableau Public Desktop.
2. Select the Introduction dashboard, then the analytic dashboard tabs.
3. To work with the unpackaged TWB, clone the repository and keep the Data directory beside the TWB. If Tableau prompts for a text file, point it to the corresponding CSV.

## Analytics management approach

Agree on the intended decision with provider, clinical and operational partners. Establish the denominator, attribution window and approved definition before creating a deliverable. Review the panel/cohort breakdown, investigate outliers, reconcile the source totals, and share a concise decision summary. Prioritize follow-up analyses using patient impact, urgency, feasibility and data maturity. Track commitments and on-time completion in the analytics delivery dashboard.

## Validation

Run `python build_workbook.py` to regenerate the workbook, the packaged file, the calculation dictionary and SQL validation outputs. The build uses Python's standard library. The 928 checks compare independently computed arithmetic and SQL results for all 40 measures across the portfolio, partner, month and available cohort slices. The generated XML and archive references were checked. Tableau Desktop rendering and live calculation execution have not been tested in this environment. All example data and operational thresholds are illustrative.
