"""Scenarios drawn from build-doc.md.

Each one is a claim the build document makes about what the tool should catch. If a
scenario here stops passing, the product has stopped doing the thing it exists for.
"""

SCENARIOS = [
    {
        "name": "on ODSP, never applied for the DTC (build-doc.md s4)",
        "answers": {
            "q_ontario": "yes",
            "q_age_band": "18-64",
            "q_odsp_status": "receiving",
            "q_dtc_status": "never",
            "q_filed_return": "yes",
        },
        "expect_checks": ["odsp-without-dtc"],
        "expect_in_sequence": ["dtc"],
        "expect_not_in_sequence": ["tdp"],  # ODB is automatic on ODSP
    },
    {
        "name": "holds the DTC, never applied to ODSP (build-doc.md s4)",
        "answers": {
            "q_ontario": "yes",
            "q_age_band": "18-64",
            "q_dtc_status": "approved",
            "q_odsp_status": "never",
            "q_impairment_duration": "year-plus",
            "q_filed_return": "yes",
        },
        "expect_checks": ["dtc-without-odsp", "dtc-approved-no-retro", "cdb-backpay-clock"],
        "expect_in_sequence": ["odsp", "cdb", "dtc-retroactive"],
        "expect_not_in_sequence": [],
    },
    {
        "name": "ODSP determination pending with drug costs (build-doc.md s5.2)",
        "answers": {
            "q_ontario": "yes",
            "q_age_band": "18-64",
            "q_odsp_status": "applied-waiting",
            "q_dtc_status": "never",
            "q_drug_costs": "high",
            "q_filed_return": "yes",
        },
        "expect_checks": ["odsp-pending-no-drug-coverage"],
        "expect_in_sequence": ["tdp"],
        "expect_not_in_sequence": ["odb"],
    },
    {
        "name": "nothing filed (build-doc.md s6 step 1)",
        "answers": {"q_filed_return": "no", "q_ontario": "yes", "q_age_band": "18-64"},
        "expect_checks": ["nothing-filed"],
        "expect_in_sequence": ["file-tax-return"],
        "expect_not_in_sequence": [],
    },
    {
        "name": "DTC refused, review not started (build-doc.md s8 angle 3)",
        "answers": {
            "q_ontario": "yes",
            "q_age_band": "18-64",
            "q_dtc_status": "denied",
            "q_odsp_status": "never",
            "q_filed_return": "yes",
        },
        "expect_checks": ["dtc-denied-plan-review"],
        "expect_in_sequence": ["dtc"],
        "expect_not_in_sequence": [],
    },
    {
        "name": "senior with drug costs, no disability status (build-doc.md s5.2)",
        "answers": {"q_ontario": "yes", "q_age_band": "65plus", "q_filed_return": "yes"},
        "expect_checks": ["senior-drug-coverage"],
        "expect_in_sequence": ["odb"],
        "expect_not_in_sequence": [],
    },
]
