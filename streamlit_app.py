"""VelozaPay | Internal Controls & Third-Party Risk Audit (portfolio simulation).

All entities and records are fictional / synthetic. Run: streamlit run streamlit_app.py
"""

import io

import altair as alt
import numpy as np
import polars as pl
import streamlit as st

SEED = 42
N_RECORDS = 10_000

st.set_page_config(page_title="VelozaPay Internal Audit", page_icon="🔍", layout="wide")


# ---------------------------------------------------------------------------
# Synthetic data
# ---------------------------------------------------------------------------
@st.cache_data
def generate_data(n: int = N_RECORDS, seed: int = SEED) -> pl.DataFrame:
    """Build a reproducible population with deliberately seeded exceptions.

    Data generation is independent of the sidebar thresholds, so changing a
    threshold re-tests the same population.
    """
    rng = np.random.default_rng(seed)

    credit_score = np.clip(rng.normal(690, 55, n), 300, 850).round().astype(int)
    dti = np.clip(rng.normal(31, 8, n), 5, 65).round(1)

    # Simulated lender decision: a 640 / 43% rule, plus about 2% manual overrides.
    meets_policy = (credit_score >= 640) & (dti <= 43)
    approved = meets_policy | (rng.random(n) < 0.02)

    # Money is held in whole cents to avoid floating-point tolerance errors.
    authorized = rng.integers(1_000, 250_000, n)

    has_fee = rng.random(n) < 0.25
    fee = np.where(has_fee, rng.choice([500, 800, 1_500, 2_500], n), 0)
    disclosed = ~(has_fee & (rng.random(n) < 0.04))

    status = rng.choice(["Settled", "Pending", "Failed"], n, p=[0.90, 0.07, 0.03])
    variance = np.zeros(n, dtype=int)
    breaks = rng.random(n) < 0.025
    size = rng.integers(1, 2_500, n)
    sign = rng.choice([-1, 1], n)
    variance[breaks] = (size * sign)[breaks]
    settled = np.maximum(authorized + variance, 0)

    # A declined application never reaches billing or the card network.
    fee = np.where(approved, fee, 0)
    disclosed = disclosed | ~approved
    status = np.where(approved, status, "Declined")

    return (
        pl.DataFrame(
            {
                "transaction_id": [f"VP-{i:06d}" for i in range(1, n + 1)],
                "product": rng.choice(["BNPL", "Installment Card"], n, p=[0.6, 0.4]),
                "credit_score": credit_score,
                "dti_pct": dti,
                "approved": approved,
                "fee_cents": fee,
                "fee_disclosed": disclosed,
                "status": status,
                "authorized_cents": authorized,
                "settled_cents": settled,
            }
        )
        .with_columns(
            settled_cents=pl.when(pl.col("status") == "Settled").then(pl.col("settled_cents")),
        )
        .with_columns(
            fee_charged=pl.col("fee_cents") / 100,
            authorized_amount=pl.col("authorized_cents") / 100,
            settled_amount=pl.col("settled_cents") / 100,
        )
    )


# ---------------------------------------------------------------------------
# Control testing
# ---------------------------------------------------------------------------
def run_controls(df: pl.DataFrame, min_score: int, max_dti: float, tolerance: float) -> pl.DataFrame:
    tolerance_cents = round(tolerance * 100)
    variance_cents = pl.col("settled_cents") - pl.col("authorized_cents")
    return (
        df.with_columns(
            ctrl01_exception=pl.col("approved")
            & ((pl.col("credit_score") < min_score) | (pl.col("dti_pct") > max_dti)),
            ctrl02_exception=(pl.col("fee_cents") > 0) & ~pl.col("fee_disclosed"),
            ctrl03_exception=(pl.col("status") == "Settled")
            & (variance_cents.abs() > tolerance_cents).fill_null(False),
            settlement_variance=variance_cents / 100,
        )
        .with_columns(
            exception_count=pl.sum_horizontal(
                "ctrl01_exception", "ctrl02_exception", "ctrl03_exception"
            )
        )
        .drop("fee_cents", "authorized_cents", "settled_cents")
    )


def summarize(results: pl.DataFrame) -> pl.DataFrame:
    """Each control is measured against its own applicable population."""
    specs = [
        ("CTRL-01", "Underwriting policy", pl.col("approved"), "ctrl01_exception"),
        ("CTRL-02", "Fee disclosure", pl.col("fee_charged") > 0, "ctrl02_exception"),
        ("CTRL-03", "Settlement reconciliation", pl.col("status") == "Settled", "ctrl03_exception"),
    ]
    rows = []
    for control_id, name, in_scope, flag in specs:
        population = results.filter(in_scope).height
        exceptions = int(results[flag].sum())
        rows.append(
            {
                "Control ID": control_id,
                "Control": name,
                "Population tested": population,
                "Exceptions": exceptions,
                "Exception rate (%)": round(100 * exceptions / population, 2) if population else 0.0,
                "Result": "Exceptions noted" if exceptions else "No exceptions noted",
            }
        )
    return pl.DataFrame(rows)


def build_rcm(summary: pl.DataFrame, min_score: int, max_dti: float, tolerance: float) -> pl.DataFrame:
    details = pl.DataFrame(
        {
            "Control ID": ["CTRL-01", "CTRL-02", "CTRL-03"],
            "Risk": [
                "Credit is approved outside the configured underwriting policy.",
                "A consumer is charged a fee that was not disclosed.",
                "Settled amounts differ from authorized amounts, causing misstatement or disputes.",
            ],
            "Control owner": [
                "Meridian National Bank",
                "VelozaPay Platform",
                "PulsarNet Card Network",
            ],
            "Control description": [
                f"System blocks approval if score < {min_score} or DTI > {max_dti:.0f}%.",
                "System blocks a fee unless the disclosure indicator is recorded.",
                f"Differences above ${tolerance:,.2f} are flagged for investigation.",
            ],
            "Control type": [
                "Preventative / Automated",
                "Preventative / Automated",
                "Detective / Automated",
            ],
            "Test procedure": [
                "Re-perform the policy rule on all approved applications.",
                "Inspect the disclosure indicator on all transactions with a fee.",
                "Recalculate settled minus authorized on all settled transactions.",
            ],
        }
    )
    return details.join(summary.drop("Control"), on="Control ID", how="left", maintain_order="left")


def build_workpaper(
    summary: pl.DataFrame,
    results: pl.DataFrame,
    min_score: int,
    max_dti: float,
    tolerance: float,
) -> str:
    flagged = results.filter(pl.col("exception_count") > 0).height
    breaks = results.filter(pl.col("ctrl03_exception"))["settlement_variance"]
    table = "\n".join(
        f"| {r['Control ID']} | {r['Control']} | {r['Population tested']:,} | "
        f"{r['Exceptions']:,} | {r['Exception rate (%)']:.2f}% | {r['Result']} |"
        for r in summary.iter_rows(named=True)
    )
    return f"""# VelozaPay Internal Audit Workpaper

**Simulation only. All entities and data are fictional.**

## Objective
Test underwriting compliance, fee disclosure and settlement accuracy.

## Population and method
{results.height:,} synthetic records (random seed {SEED}). Full-population testing with Polars.

## Parameters
- Minimum credit score: {min_score}
- Maximum DTI: {max_dti:.0f}%
- Settlement tolerance: ${tolerance:,.2f}

## Results
| Control | Name | Population | Exceptions | Rate | Result |
|---|---|---:|---:|---:|---|
{table}

- Unique records with at least one exception: {flagged:,} ({100 * flagged / results.height:.2f}%)
- Gross settlement variance on exceptions: ${breaks.abs().sum():,.2f}
- Net settlement variance on exceptions (settled - authorized): ${breaks.sum():,.2f}

## Limitations
Exceptions are indicators for follow-up, not confirmed findings or legal violations.
The test does not assess the design or operating effectiveness of any real control.

## Sign-off
Prepared by: ______________________  Date: ____________

Reviewed by: ______________________  Date: ____________
"""


def to_parquet_bytes(df: pl.DataFrame) -> bytes:
    buffer = io.BytesIO()
    df.write_parquet(buffer)
    return buffer.getvalue()


# ---------------------------------------------------------------------------
# Sidebar and calculations
# ---------------------------------------------------------------------------
st.sidebar.header("Policy thresholds")
st.sidebar.caption("Illustrative internal assumptions, not regulatory requirements.")
min_score = st.sidebar.slider("Minimum credit score", 580, 740, 640, 5)
max_dti = st.sidebar.slider("Maximum DTI (%)", 30, 55, 43, 1)
tolerance = st.sidebar.number_input(
    "Settlement tolerance ($)", min_value=0.00, max_value=25.00, value=0.01, step=0.01, format="%.2f"
)

results = run_controls(generate_data(), min_score, max_dti, tolerance)
summary = summarize(results)
exceptions = results.filter(pl.col("exception_count") > 0)

st.title("VelozaPay | Internal Controls & Third-Party Risk Audit")
st.caption("Portfolio simulation · Synthetic, non-production data · All entities are fictional")

tab1, tab2, tab3 = st.tabs(
    ["📊 Dashboard & Control Testing", "🗂️ Risk & Control Matrix", "📋 Business Case & Scope"]
)

# ---------------------------------------------------------------------------
# Tab 1
# ---------------------------------------------------------------------------
with tab1:
    gross_variance = results.filter(pl.col("ctrl03_exception"))["settlement_variance"].abs().sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Records tested", f"{results.height:,}")
    c2.metric("Records with exceptions", f"{exceptions.height:,}")
    c3.metric("Overall exception rate", f"{100 * exceptions.height / results.height:.2f}%")
    c4.metric("Gross settlement variance", f"${gross_variance:,.2f}")

    left, right = st.columns(2)
    with left:
        st.subheader("Exception rate by control")
        chart_data = summary.to_pandas()
        chart_data["Exception rate label"] = chart_data["Exception rate (%)"].map(
            lambda rate: f"{rate:.2f}%"
        )
        max_rate = chart_data["Exception rate (%)"].max()
        rate_scale = alt.Scale(domainMax=max_rate * 1.15 if max_rate else 1)
        bars = (
            alt.Chart(chart_data)
            .mark_bar(color="#E45756")
            .encode(
                x=alt.X("Exception rate (%):Q", scale=rate_scale),
                y=alt.Y("Control:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
                tooltip=["Control ID", "Population tested", "Exceptions", "Exception rate (%)"],
            )
            .properties(height=320)
        )
        bar_labels = (
            alt.Chart(chart_data)
            .mark_text(align="left", dx=5)
            .encode(
                x=alt.X("Exception rate (%):Q", scale=rate_scale),
                y=alt.Y("Control:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
                text="Exception rate label:N",
            )
        )
        st.altair_chart(bars + bar_labels, width="stretch")

    with right:
        st.subheader("Approved applications: score vs. DTI")
        approved = results.filter(pl.col("approved"))
        # Plot every exception and a sample of passes to keep the chart responsive.
        passed = approved.filter(~pl.col("ctrl01_exception"))
        plot_data = pl.concat(
            [
                approved.filter(pl.col("ctrl01_exception")),
                passed.sample(min(1_500, passed.height), seed=SEED),
            ]
        ).with_columns(
            result=pl.when(pl.col("ctrl01_exception"))
            .then(pl.lit("Exception"))
            .otherwise(pl.lit("Pass"))
        )
        points = (
            alt.Chart(plot_data.to_pandas())
            .mark_circle(size=35, opacity=0.55)
            .encode(
                x=alt.X("credit_score:Q", title="Credit score", scale=alt.Scale(zero=False)),
                y=alt.Y("dti_pct:Q", title="DTI (%)"),
                color=alt.Color(
                    "result:N",
                    title="CTRL-01",
                    scale=alt.Scale(domain=["Pass", "Exception"], range=["#4C78A8", "#E45756"]),
                ),
                tooltip=["transaction_id", "credit_score", "dti_pct"],
            )
        )
        score_line = alt.Chart(alt.Data(values=[{"v": min_score}])).mark_rule(strokeDash=[5, 5]).encode(x="v:Q")
        dti_line = alt.Chart(alt.Data(values=[{"v": max_dti}])).mark_rule(strokeDash=[5, 5]).encode(y="v:Q")
        st.altair_chart((points + score_line + dti_line).properties(height=320), width="stretch")
        st.caption("All 10,000 records are tested for approved applications (credit score vs. DTI ratio); passing points are capped at a 1,500-record sample to prevent browser lag and overplotting.")

    st.subheader("Control results")
    st.dataframe(summary, width="stretch", hide_index=True)

    st.subheader("Exception population")
    labels = {
        "CTRL-01 Underwriting": "ctrl01_exception",
        "CTRL-02 Fee disclosure": "ctrl02_exception",
        "CTRL-03 Settlement": "ctrl03_exception",
    }
    selected = st.multiselect("Filter by control", list(labels), default=list(labels))
    if selected:
        view = exceptions.filter(pl.any_horizontal([labels[s] for s in selected]))
    else:
        view = exceptions.clear()
    st.write(f"{view.height:,} records shown")
    st.dataframe(view, width="stretch", hide_index=True)

    d1, d2, d3 = st.columns(3)
    d1.download_button(
        "Download filtered exceptions (Parquet)",
        to_parquet_bytes(view),
        "velozapay_exceptions.parquet",
        "application/octet-stream",
    )
    d2.download_button(
        "Download full population (Parquet)",
        to_parquet_bytes(results),
        "velozapay_population.parquet",
        "application/octet-stream",
    )
    d3.download_button(
        "Download audit workpaper (Markdown)",
        build_workpaper(summary, results, min_score, max_dti, tolerance),
        "velozapay_audit_workpaper.md",
        "text/markdown",
    )

# ---------------------------------------------------------------------------
# Tab 2
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("Risk & Control Matrix")
    rcm = build_rcm(summary, min_score, max_dti, tolerance)
    for row in rcm.iter_rows(named=True):
        with st.expander(f"{row['Control ID']} · {row['Control owner']} · {row['Result']}", expanded=True):
            st.markdown(f"**Risk:** {row['Risk']}")
            st.text(f"Control: {row['Control description']}")
            st.markdown(f"**Type:** {row['Control type']}")
            st.markdown(f"**Test procedure:** {row['Test procedure']}")
            st.markdown(
                f"**Exceptions:** {row['Exceptions']:,} of {row['Population tested']:,} "
                f"({row['Exception rate (%)']:.2f}%)"
            )
    st.download_button(
        "Download RCM (CSV)",
        rcm.write_csv(),
        "velozapay_rcm.csv",
        "text/csv",
    )

# ---------------------------------------------------------------------------
# Tab 3
# ---------------------------------------------------------------------------
with tab3:
    st.markdown(
        """
### Business case
VelozaPay is a fictional fintech offering installment card and Buy Now, Pay Later (BNPL)
products. It relies on two third parties, so a control failure at either one can become
VelozaPay's customer, financial and reputational problem.

| Stakeholder | Responsibility |
|---|---|
| Meridian National Bank | Underwriting and credit origination |
| VelozaPay Platform | Onboarding, billing and fee disclosure |
| PulsarNet Card Network | Authorization and settlement |

### Audit objectives
1. Evaluate compliance with the underwriting policy.
2. Identify fees charged without a disclosure indicator.
3. Reconcile authorized and settled amounts.
4. Quantify exceptions and retain evidence that can be re-performed.

### Methodology
A fixed-seed synthetic population is generated, then every applicable record is tested
(no sampling). Each exception rate uses that control's own population: approved
applications, transactions with a fee, or settled transactions.

### Benchmark and regulatory rationale
| Parameter | Default | Basis |
|---|---|---|
| Minimum credit score | 640 | Internal assumption. It sits inside FICO's "Fair" band (580 to 669). No regulation sets this minimum. |
| Maximum DTI | 43% | Internal assumption borrowed from the former General Qualified Mortgage limit. The CFPB replaced that limit with price-based thresholds (2020). It was a mortgage rule, not a BNPL or card rule. |
| Undisclosed fees | Zero tolerance | Internal objective informed by Regulation Z disclosure rules and the Dodd-Frank UDAAP prohibition (12 U.S.C. §§ 5531, 5536). |
| Settlement tolerance | $0.01 | Internal rounding assumption, not an industry standard. |

**BNPL note:** The CFPB withdrew its 2024 BNPL interpretive rule in May 2025. Do not assume
that all credit card rules under Regulation Z apply to every BNPL product. Applicability
depends on the product structure and on federal and state law.

### Scope and limitations
- In scope: the three automated tests above.
- Out of scope: model validation, fair lending, AML/KYC, information security, and
  third-party contract or SOC report review.
- The disclosure indicator does not test the timing, content or clarity of a disclosure.
- The data contains deliberately seeded exceptions, so rates say nothing about real institutions.
- This is not a legal compliance assessment.

### References (APA 7th edition)
Consumer Financial Protection Bureau. (n.d.). *Buy now, pay later (BNPL) products.*
https://www.consumerfinance.gov/compliance/compliance-resources/consumer-cards-resources/buy-now-pay-later-bnpl-products/

Consumer Financial Protection Bureau. (2012, October 1). *Unfair, deceptive, or abusive acts or
practices (UDAAPs) examination procedures.*
https://www.consumerfinance.gov/compliance/supervision-examinations/unfair-deceptive-or-abusive-acts-or-practices-udaaps-examination-procedures/

Consumer Financial Protection Bureau. (2020). *Qualified mortgage definition under the Truth in
Lending Act (Regulation Z): General QM loan definition.*
https://www.consumerfinance.gov/rules-policy/final-rules/qualified-mortgage-definition-under-truth-lending-act-regulation-z-general-qm-loan-definition/

General disclosure requirements, 12 C.F.R. § 1026.5 (n.d.).
https://www.ecfr.gov/current/title-12/chapter-X/part-1026/subpart-B/section-1026.5

myFICO. (n.d.). *What is a FICO® Score and why is it important?*
https://www.myfico.com/credit-education/what-is-a-fico-score
"""
    )
