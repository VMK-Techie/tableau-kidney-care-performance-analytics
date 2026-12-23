SELECT Panel,
  SUM(MemberMonths) AS "Attributed member-months",
  SUM(EducationDue) AS "Education opportunities",
  1.0 * (100*SUM(EducationDue)) / NULLIF((SUM(MemberMonths)), 0) AS "Education due per 100 member-months",
  SUM(CASE WHEN Cohort='Kidney failure' THEN MemberMonths ELSE 0 END) AS "Kidney failure member-months"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(EducationDone) AS "Education completions",
  1.0 * (SUM(EducationDone)) / NULLIF((SUM(EducationDue)), 0) AS "Education completion rate",
  SUM(EducationDue)-SUM(EducationDone) AS "Outstanding education opportunities",
  1.0 * ((SUM(EducationDue)-SUM(EducationDone))) / NULLIF((SUM(EducationDue)), 0) AS "Education incomplete rate"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(GapsDue) AS "Quality gaps due",
  1.0 * (SUM(GapsClosed)) / NULLIF((SUM(GapsDue)), 0) AS "Gap closure rate",
  SUM(GapsDue)-SUM(GapsClosed) AS "Unresolved gaps",
  SUM(GapsClosed) AS "Quality gaps completed"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(Admissions) AS "Inpatient admissions",
  1.0 * (1000*SUM(Admissions)) / NULLIF((SUM(MemberMonths)), 0) AS "Admissions per 1000 member-months",
  1.0 * (1000*SUM(EDVisits)) / NULLIF((SUM(MemberMonths)), 0) AS "ED visits per 1000 member-months",
  SUM(EDVisits) AS "Emergency visits"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(EligibleDischarges) AS "Eligible discharges",
  1.0 * (SUM(Followups)) / NULLIF((SUM(EligibleDischarges)), 0) AS "Seven-day follow-up rate",
  SUM(EligibleDischarges)-SUM(Followups) AS "Discharges without timely follow-up",
  SUM(Followups) AS "Timely follow-up completions"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(Readmissions) AS "Index discharges with return",
  1.0 * (SUM(Readmissions)) / NULLIF((SUM(EligibleDischarges)), 0) AS "Observed 30-day return rate",
  SUM(EligibleDischarges)-SUM(Readmissions) AS "Discharges without return",
  1.0 * ((SUM(EligibleDischarges)-SUM(Readmissions))) / NULLIF((SUM(EligibleDischarges)), 0) AS "Observed no-return share"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(MedicalPaid) AS "Medical plan payments",
  1.0 * (SUM(MedicalPaid)) / NULLIF((SUM(MemberMonths)), 0) AS "Medical paid PMPM",
  1.0 * ((SUM(MedicalPaid)-SUM(InpatientPaid))) / NULLIF((SUM(MemberMonths)), 0) AS "Other medical paid PMPM",
  1.0 * (SUM(InpatientPaid)) / NULLIF((SUM(MedicalPaid)), 0) AS "Inpatient share of medical paid"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(InpatientPaid) AS "Inpatient plan payments",
  1.0 * (SUM(InpatientPaid)) / NULLIF((SUM(Admissions)), 0) AS "Paid per inpatient admission",
  1.0 * (SUM(InpatientPaid)) / NULLIF((SUM(MemberMonths)), 0) AS "Inpatient paid PMPM",
  SUM(MedicalPaid)-SUM(InpatientPaid) AS "Non-inpatient plan payments"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(FinalClaims) AS "Finalized claims",
  SUM(Denied) AS "Fully denied claims",
  1.0 * (SUM(Denied)) / NULLIF((SUM(FinalClaims)), 0) AS "Final denial rate",
  SUM(FinalClaims)-SUM(Denied) AS "Claims with payable lines"
FROM Care GROUP BY Panel ORDER BY Panel;

SELECT Panel,
  SUM(Requests) AS "Incoming requests",
  1.0 * (SUM(OnTime)) / NULLIF((SUM(Delivered)), 0) AS "On-time delivery rate",
  1.0 * (SUM(ReviewDays)) / NULLIF((SUM(Delivered)), 0) AS "Mean review days",
  SUM(Delivered) AS "Completed deliverables"
FROM Delivery GROUP BY Panel ORDER BY Panel;
