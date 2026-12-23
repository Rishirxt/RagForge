"""Human-reviewed retrieval judgments for the Meridian employee handbook.

Judgments use distinctive evidence passages rather than ingestion-generated
chunk UUIDs. Re-ingestion may change chunk boundaries and IDs; the evaluator
maps each passage to its current chunk and reports missing or duplicate hits.
The evidence strings are positive labels, not examples inferred from retrieval.
"""

DATASET_VERSION = "meridian-handbook-v2"

EVALUATION_DATASET = [
    {
        "query": "What authentication requirements apply when accessing internal systems?",
        "relevant_evidence": ["Multi-factor authentication (MFA) is required for access to all internal systems"],
    },
    {
        "query": "How often must employees change their network passwords?",
        "relevant_evidence": ["rotate their network passwords every 90 days"],
    },
    {
        "query": "How many paid vacation days does an employee receive after four years of service?",
        "relevant_evidence": ["Employees with 3 to 7 years of service accrue 25 PTO days per year"],
    },
    {
        "query": "How much PTO can employees carry over into the next year?",
        "relevant_evidence": ["roll over up to 5 unused PTO days into the following year"],
    },
    {
        "query": "Which days are hybrid employees expected to work from the office?",
        "relevant_evidence": ["work on-site on Tuesdays, Wednesdays, and Thursdays"],
    },
    {
        "query": "What financial support do remote employees receive for their home office and internet?",
        "relevant_evidence": [
            "one-time home office stipend of $750",
            "monthly internet reimbursement of $40",
        ],
    },
    {
        "query": "What medical insurance plans are available to employees?",
        "relevant_evidence": ["Meridian Basic and Meridian Plus"],
    },
    {
        "query": "How much does Meridian contribute toward an employee's 401(k)?",
        "relevant_evidence": ["matches 401(k) contributions dollar-for-dollar up to 4%"],
    },
    {
        "query": "What is the company's policy on business travel expenses?",
        "relevant_evidence": [
            "per diem of $65 for domestic travel and $95 for international travel",
            "Any single expense exceeding $500 requires written approval",
        ],
    },
    {
        "query": "When are formal employee performance reviews conducted?",
        "relevant_evidence": ["Formal performance reviews take place twice per year, in April and October"],
    },
    {
        "query": "How much parental leave is available to birth and non-birth parents?",
        "relevant_evidence": ["Birth parents are eligible for 16 weeks", "Non-birth parents, including adoptive and foster parents, are eligible for 8 weeks"],
    },
    {
        "query": "Who should employees contact about benefits questions?",
        "relevant_evidence": ["Direct all benefits questions to benefits@meridianrobotics.example"],
    },
    {
        "query": "Can I work from home on Fridays?",
        "relevant_evidence": ["Mondays and Fridays available for remote work"],
    },
    {
        "query": "Which weekdays allow employees to work remotely?",
        "relevant_evidence": ["Mondays and Fridays available for remote work"],
    },
]
