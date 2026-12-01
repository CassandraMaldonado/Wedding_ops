# Dashboard for WeddingOps.

from dataclasses import replace
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from wedding_ops.assistant import answer
from wedding_ops.data import (
    WeddingData,
    list_profiles,
    load_wedding,
    sample_wedding,
    save_wedding,
)
from wedding_ops.planner import (
    attendance_forecast,
    budget_summary,
    guest_count_scenario,
    seating_plan,
    upcoming_payments,
    vendor_scores,
)

st.set_page_config(
    page_title="WeddingOps",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=Allura&family=Cormorant+Garamond:wght@400;500;600;700&family=Manrope:wght@400;500;600;700&display=swap');
:root {--ink:#1b1918;--gold:#947532;--gold-light:#dec993;--ivory:#faf9f5;--line:#e7dfcf;}
.stApp {background:var(--ivory);color:var(--ink);font-family:Manrope,sans-serif;}
.block-container {max-width:1350px;padding-top:2.25rem;padding-bottom:4rem;}
h1,h2,h3 {font-family:'Cormorant Garamond',Georgia,serif!important;font-weight:600!important;letter-spacing:-.015em;color:var(--ink);}
h1 {font-size:3rem!important;} h2 {font-size:2.25rem!important;} h3 {font-size:1.7rem!important;}
[data-testid="stSidebar"] {background:#171615!important;border-right:1px solid #b69a5b;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1 {color:#f6f1e6!important;}
[data-testid="stSidebar"] h1 {font-family:'Cormorant Garamond',Georgia,serif!important;font-size:2.4rem!important;}
[data-testid="stSidebar"] input {color:#1b1918!important;}
[data-testid="stSidebar"] hr {border-color:#8a754a!important;opacity:.55;}
.eyebrow {font:600 .7rem Manrope,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:#806420;}
.hero {position:relative;overflow:hidden;text-align:center;background:#191817;color:#f7f1e4;padding:3.8rem 3rem 3.2rem;min-height:340px;border:1px solid #a58a4d;outline:1px solid #67532e;outline-offset:-13px;background-image:radial-gradient(ellipse at top right,#8b6f3438,transparent 46%),radial-gradient(ellipse at bottom left,#8b6f3426,transparent 50%);}
.hero:before {content:'✦';display:block;color:#d9c084;font-size:1.45rem;margin-bottom:.5rem;}
.hero .eyebrow {color:#d5bc7f;font-size:.72rem;letter-spacing:.25em;}
.hero h1 {font-family:'Cormorant Garamond',Georgia,serif!important;color:#fbf7ec!important;font-size:4.4rem!important;line-height:.95;letter-spacing:.01em;margin:.7rem auto 1.25rem;}
.hero h1 em {font-family:'Allura',cursive;font-weight:400;color:#d8bd7d;font-size:1.08em;}
.hero p {max-width:690px;margin-left:auto;margin-right:auto;color:#e9dfc7;line-height:1.7;font-size:.92rem;}
.pill {display:inline-block;border-top:1px solid #8f784b;border-bottom:1px solid #8f784b;padding:8px 10px;margin:1.1rem .25rem 0;font:600 .65rem Manrope,sans-serif;letter-spacing:.11em;color:#f3ead8;}
.card {background:#fff;border:1px solid var(--line);border-top:2px solid #b79a59;padding:1.2rem 1rem;min-height:128px;text-align:center;}
.card span {font:600 .65rem Manrope,sans-serif;letter-spacing:.12em;color:#806d43;}
.card b {display:block;font-family:'Cormorant Garamond',Georgia,serif;color:#24201b;font-size:2.1rem;margin-top:.45rem;}
.section {border-top:1px solid var(--line);margin:2.5rem 0 1.5rem;}
.assistant {background:#f4f1e8;border:1px solid #ddcfb1;padding:1.3rem;}.assistant p{line-height:1.7;}
.stButton>button {background:#1c1a18;color:#f9f4e8;border:1px solid #9d834c;border-radius:2px;font-weight:600;}
.stButton>button:hover {background:#967936;color:#fff;border-color:#967936;}
[data-testid="stMetric"] {background:#fff;border:1px solid var(--line);padding:.9rem;}
@media(max-width:700px){.hero{padding:2.6rem 1.5rem}.hero h1{font-size:3.15rem!important}.block-container{padding-top:1.25rem}.card{min-height:100px}}
</style>""",
    unsafe_allow_html=True,
)

profiles = list_profiles()
if "active_profile" not in st.session_state:
    st.session_state.active_profile = profiles[0] if profiles else "demo"

if st.session_state.active_profile == "demo":
    data = sample_wedding()
else:
    data = load_wedding(st.session_state.active_profile)
budget = budget_summary(data)
attendance = attendance_forecast(data.guests, getattr(data, "expected_guests", None))

def save_current_wedding(updated_data: WeddingData) -> None:
    if st.session_state.active_profile == "demo":
        saved_profile = save_wedding(updated_data, "My wedding")
        st.session_state.active_profile = saved_profile
    else:
        save_wedding(updated_data, st.session_state.active_profile)
    st.success("Changes saved.")


with st.sidebar:
    st.markdown("# ✦ WeddingOps")
    st.caption("YOUR PLANNING COMMAND CENTER")
    st.divider()
    profile_options = ["demo"] + [name for name in profiles if name != "demo"]
    selected_profile = st.selectbox(
        "Wedding profile",
        profile_options,
        index=profile_options.index(st.session_state.active_profile) if st.session_state.active_profile in profile_options else 0,
        format_func=lambda name: "Demo wedding" if name == "demo" else name,
    )
    if selected_profile != st.session_state.active_profile:
        st.session_state.active_profile = selected_profile
        st.rerun()

    with st.expander("Wedding details", expanded=False):
        couple_name = st.text_input(
            "Bride & partner",
            value=data.couple_name,
            key=f"couple_{st.session_state.active_profile}",
        )
        venue = st.text_input(
            "Venue", value=data.venue, key=f"venue_{st.session_state.active_profile}"
        )
        wedding_date = st.date_input(
            "Wedding date",
            value=data.wedding_date,
            key=f"date_{st.session_state.active_profile}",
        )
        wedding_budget = st.number_input(
            "Total budget",
            min_value=0.0,
            step=500.0,
            value=float(data.budget),
            key=f"budget_{st.session_state.active_profile}",
        )
        overridden_committed = getattr(data, "committed", None)
        committed_default = (
            float(overridden_committed)
            if overridden_committed is not None
            else float(budget["committed"])
        )
        committed = st.number_input(
            "Committed spend",
            min_value=0.0,
            step=500.0,
            value=committed_default,
            key=f"committed_{st.session_state.active_profile}",
        )
        paid_default = (
            float(getattr(data, "paid", None))
            if getattr(data, "paid", None) is not None
            else float(budget["paid"])
        )
        paid = st.number_input(
            "Money spent / paid",
            min_value=0.0,
            step=500.0,
            value=paid_default,
            key=f"paid_{st.session_state.active_profile}",
        )
        expected_guests = st.number_input(
            "Expected guests",
            min_value=0,
            step=1,
            value=int(
                getattr(data, "expected_guests", None)
                if getattr(data, "expected_guests", None) is not None
                else attendance["expected"]
            ),
            key=f"expected_guests_{st.session_state.active_profile}",
        )
        profile_name = st.text_input(
            "Profile name",
            value=""
            if st.session_state.active_profile == "demo"
            else st.session_state.active_profile,
        )
        if st.button("Save wedding", use_container_width=True):
            name = profile_name.strip() or couple_name.strip() or "My wedding"
            saved_profile = save_wedding(
                replace(data,
                    budget=float(wedding_budget),
                    wedding_date=wedding_date,
                    vendors=data.vendors,
                    guests=data.guests,
                    categories=data.categories,
                    couple_name=couple_name.strip() or "My wedding",
                    venue=venue.strip() or "Venue to be confirmed",
                    committed=float(committed),
                    expected_guests=int(expected_guests),
                    paid=float(paid),
                ),
                name,
            )
            st.session_state.active_profile = saved_profile
            st.success("Wedding details saved.")
            st.rerun()
    st.divider()
    page = st.radio(
        "Go to",
        [
            "Overview",
            "Budget & payments",
            "Vendors",
            "Guests & seating",
            "Planning assistant",
        ],
    )
    st.divider()
    st.caption(f"{data.couple_name}")
    st.caption(f"Wedding date\n\n**{data.wedding_date:%B %d, %Y}**")
    st.caption(f"Venue\n\n**{data.venue}**")

if page == "Overview":
    st.markdown(
        '<div class="hero"><p class="eyebrow">{}</p><h1>Plan the day.<br><em>Keep the calm.</em></h1><p>WeddingOps brings {} — your budget, vendors, guests, contracts, payment dates, and planning decisions — into one place.</p><span class="pill">{}</span><span class="pill">{:%B %d, %Y}</span><span class="pill">{} EXPECTED GUESTS</span></div>'.format(
            data.couple_name.upper(),
            data.venue,
            data.venue,
            data.wedding_date,
            attendance["expected"],
        ),
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section"></div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.markdown(
        f'<div class="card"><span>TOTAL BUDGET</span><b>${budget["budget"]:,.0f}</b></div>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        f'<div class="card"><span>COMMITTED</span><b>${budget["committed"]:,.0f}</b></div>',
        unsafe_allow_html=True,
    )
    c3.markdown(
        f'<div class="card"><span>STILL AVAILABLE</span><b>${budget["remaining"]:,.0f}</b></div>',
        unsafe_allow_html=True,
    )
    c4.markdown(
        f'<div class="card"><span>EXPECTED GUESTS</span><b>{attendance["expected"]}</b></div>',
        unsafe_allow_html=True,
    )
    c5.markdown(
        f'<div class="card"><span>MONEY SPENT</span><b>${budget["paid"]:,.0f}</b></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section"></div>', unsafe_allow_html=True)
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.subheader("Budget by category")
        categories = data.categories.melt(
            id_vars="category",
            value_vars=["planned", "committed"],
            var_name="type",
            value_name="amount",
        )
        chart = px.bar(
            categories,
            x="category",
            y="amount",
            color="type",
            barmode="group",
            color_discrete_map={"planned": "#c9a54b", "committed": "#a7832d"},
        )
        chart.update_layout(
            height=350,
            margin={"l": 0, "r": 0, "t": 10, "b": 0},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend_title_text="",
        )
        st.plotly_chart(
            chart, use_container_width=True, config={"displayModeBar": False}
        )
    with right:
        st.subheader("What needs attention")
        payments = upcoming_payments(data)
        st.write(f"**{len(payments)} payments** are due in the next 45 days.")
        st.write(
            f"**{len(data.vendors[data.vendors.contract != 'Signed'])} vendors** still need a contract or final decision."
        )
        st.write(f"**{attendance['pending']} guests** are still pending an RSVP.")
        st.dataframe(
            payments[["vendor", "next_payment", "due"]],
            hide_index=True,
            use_container_width=True,
        )

elif page == "Budget & payments":
    st.markdown("""<style>
    .budget-title {background:#171717;color:#fff; padding:12px 18px; text-align:center; letter-spacing:.16em; font:600 16px Manrope,sans-serif; border-bottom:4px solid #b38b32;}
    .budget-band {background:#d7c395; color:#191919; padding:7px; text-align:center; letter-spacing:.12em; font:700 11px Manrope,sans-serif; margin-bottom:8px;}
    .budget-summary {background:#f7f3e9; border:1px solid #d7c395; padding:8px 5px; text-align:center; margin-bottom:5px; min-height:58px;}
    .budget-summary small {display:block; font:700 9px Manrope,sans-serif; letter-spacing:.08em; color:#756127;}
    .budget-summary strong {display:block; font:600 16px Manrope,sans-serif; color:#191919; margin-top:3px;}
    </style>""", unsafe_allow_html=True)
    st.markdown('<div class="budget-title">WEDDING BUDGET</div>', unsafe_allow_html=True)
    with st.expander("Set total budget"):
        total_budget = st.number_input("Total wedding budget", min_value=0.0, value=float(data.budget), step=100.0, key=f"total_budget_{st.session_state.active_profile}")
        if st.button("Save total budget"):
            save_current_wedding(replace(data, budget=float(total_budget)))
            st.rerun()
    expenses = data.expenses.copy()
    total_actual = float(expenses.actual.sum())
    total_paid = float(expenses.paid.sum())
    expense_budget = float(expenses.budget.sum())
    outstanding = total_actual - total_paid
    summary_col, chart_col, categories_col, pie_col = st.columns([0.8, 1.05, 1.7, 1.4], gap="small")
    with summary_col:
        for label, amount in [("WEDDING BUDGET", data.budget), ("TOTAL SPENT", total_paid),
                              ("TOTAL OUTSTANDING", outstanding), ("LEFT TO SPEND", data.budget - total_paid),
                              ("LEFT TO BUDGET", data.budget - expense_budget), ("EXPENSE BUDGET", expense_budget)]:
            st.markdown(f'<div class="budget-summary"><small>{label}</small><strong>${amount:,.2f}</strong></div>', unsafe_allow_html=True)
    with chart_col:
        st.markdown('<div class="budget-band">BUDGET VS ACTUAL</div>', unsafe_allow_html=True)
        comparison = pd.DataFrame({"Amount": ["Budget", "Actual"], "Total": [data.budget, total_actual]})
        fig = px.bar(comparison, x="Amount", y="Total", color="Amount",
                     color_discrete_map={"Budget": "#b38b32", "Actual": "#292929"})
        fig.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_tickprefix="$", xaxis_title="", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with categories_col:
        st.markdown('<div class="budget-band">EXPENSE CATEGORIES</div>', unsafe_allow_html=True)
        category_actual = expenses.groupby("category", as_index=False)["actual"].sum()
        category_budget = data.categories.groupby("category", as_index=False)["planned"].sum()
        overview = category_budget.merge(category_actual, on="category", how="outer").fillna({"planned": 0, "actual": 0})
        overview["difference"] = overview.planned - overview.actual
        st.dataframe(overview, hide_index=True, use_container_width=True, height=330,
            column_config={"category": "Category", "planned": st.column_config.NumberColumn("Budget", format="$%.0f"),
                           "actual": st.column_config.NumberColumn("Actual", format="$%.0f"),
                           "difference": st.column_config.NumberColumn("Difference", format="$%.0f")})
    with pie_col:
        st.markdown('<div class="budget-band">EXPENSE BREAKDOWN</div>', unsafe_allow_html=True)
        if expenses.empty or total_actual <= 0:
            st.info("Add actual costs below to see your expense breakdown.")
        else:
            breakdown = expenses.groupby("category", as_index=False)["actual"].sum()
            breakdown = breakdown[breakdown.actual > 0]
            fig = px.pie(breakdown, names="category", values="actual", hole=0.5,
                         color_discrete_sequence=["#b38b32", "#1c1c1c", "#ddc784", "#7d642d", "#8a8a8a", "#e8dfc4", "#4b4537"])
            fig.update_traces(textinfo="percent+label", hovertemplate="%{label}: $%{value:,.2f}<extra></extra>")
            fig.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=10), showlegend=False,
                              paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.caption("Totals use the expense list below. Spent is paid; outstanding is actual minus paid; left to budget is the wedding budget minus expense budgets. Vendor payments are tracked separately.")
    expense_col, contact_col = st.columns([1.5, 1], gap="small")
    with expense_col:
        st.markdown('<div class="budget-band">WEDDING EXPENSES</div>', unsafe_allow_html=True)
        st.caption("Enter expenses; calculated amounts update after saving.")
        display_expenses = expenses.assign(difference=expenses.budget - expenses.actual,
                                           remaining=expenses.actual - expenses.paid)
        display_expenses = display_expenses[["description", "category", "budget", "actual", "difference", "paid", "remaining", "due_by", "notes"]]
        edited = st.data_editor(display_expenses, hide_index=True, use_container_width=True, num_rows="dynamic",
            column_config={
                "description": st.column_config.TextColumn("Expense", required=True),
                "category": st.column_config.TextColumn("Category", required=True),
                "budget": st.column_config.NumberColumn("Budget ($)", min_value=0.0, required=True, format="$%.2f"),
                "actual": st.column_config.NumberColumn("Actual ($)", min_value=0.0, required=True, format="$%.2f"),
                "difference": st.column_config.NumberColumn("Difference ($)", disabled=True, format="$%.2f"),
                "paid": st.column_config.NumberColumn("Paid ($)", min_value=0.0, required=True, format="$%.2f"),
                "remaining": st.column_config.NumberColumn("Remaining ($)", disabled=True, format="$%.2f"),
                "due_by": st.column_config.TextColumn("Due by (YYYY-MM-DD)"),
                "notes": st.column_config.TextColumn("Notes"),
            }, key=f"expenses_{st.session_state.active_profile}")
        if st.button("Save expenses", type="primary"):
            required = ["description", "category", "budget", "actual", "paid"]
            dates = edited.due_by.fillna("").astype(str).str.strip()
            invalid_dates = dates.ne("") & pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce").isna()
            if edited[required].isna().any().any() or any(edited[col].astype(str).str.strip().eq("").any() for col in ["description", "category"]) or invalid_dates.any():
                st.error("Fill in the description, category and amounts, and use YYYY-MM-DD for any due dates.")
            else:
                edited = edited.drop(columns=["difference", "remaining"]).copy()
                edited["due_by"] = dates
                edited["notes"] = edited.notes.fillna("")
                save_current_wedding(replace(data, expenses=edited))
                st.rerun()
    with contact_col:
        st.markdown('<div class="budget-band">CONTACT DETAILS</div>', unsafe_allow_html=True)
        st.caption("Contacts are taken from your saved vendor list. Edit them on the Vendors page.")
        st.dataframe(data.vendors[["vendor", "category", "contact"]], hide_index=True, use_container_width=True,
                     column_config={"vendor": "Vendor", "category": "Category", "contact": "Contact"})
    with st.expander("Set category budgets"):
        st.caption("Set a planned amount for each category. Committed amounts continue to power the main overview.")
        categories = st.data_editor(data.categories[["category", "planned", "committed"]], hide_index=True, use_container_width=True, num_rows="dynamic",
            column_config={"category": st.column_config.TextColumn("Category", required=True),
                           "planned": st.column_config.NumberColumn("Category budget ($)", min_value=0, required=True, format="$%.2f"),
                           "committed": st.column_config.NumberColumn("Committed ($)", min_value=0, required=True, format="$%.2f")},
            key=f"categories_{st.session_state.active_profile}")
        if st.button("Save category budgets"):
            if categories.empty or categories[["category", "planned", "committed"]].isna().any().any() or categories.category.astype(str).str.strip().eq("").any():
                st.error("Add at least one category and fill in all fields.")
            else:
                save_current_wedding(replace(data, categories=categories, committed=None))
                st.rerun()
    st.subheader("Payments")
    st.caption("Update amounts paid and the next payment date here. Remaining balance is the total committed minus paid; it is not necessarily the amount due on that date.")
    payments_edit = st.data_editor(
        data.vendors[["vendor", "committed", "paid", "next_payment"]],
        hide_index=True, use_container_width=True,
        column_config={
            "vendor": st.column_config.TextColumn("Vendor", disabled=True),
            "committed": st.column_config.NumberColumn("Committed ($)", min_value=0, required=True, format="$%.2f"),
            "paid": st.column_config.NumberColumn("Paid ($)", min_value=0, required=True, format="$%.2f"),
            "next_payment": st.column_config.TextColumn("Next payment date (YYYY-MM-DD)", help="Leave blank if no date is set."),
        }, key=f"payments_{st.session_state.active_profile}",
    )
    if st.button("Save payment changes"):
        dates = payments_edit.next_payment.fillna("").astype(str).str.strip()
        invalid = dates.ne("") & pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce").isna()
        if invalid.any() or payments_edit[["committed", "paid"]].isna().any().any():
            st.error("Enter valid dates as YYYY-MM-DD and fill in all amounts.")
        else:
            vendors = data.vendors.copy()
            for col in ["committed", "paid", "next_payment"]:
                vendors[col] = payments_edit[col].to_numpy()
            vendors["next_payment"] = dates.to_numpy()
            save_current_wedding(replace(data, vendors=vendors, paid=None))
            st.rerun()
    st.subheader("Guest-count scenario")
    added = st.slider("Additional guests", 0, 50, 15)
    scenario = guest_count_scenario(data, added)
    a, b, c = st.columns(3)
    a.metric("NEW EXPECTED COUNT", scenario["new_expected_count"])
    b.metric("ADDED COST", f"${scenario['total']:,.0f}")
    c.metric("BUDGET LEFT", f"${budget['remaining'] - scenario['total']:,.0f}")
    st.dataframe(
        pd.DataFrame(
            list(scenario["impact"].items()), columns=["Cost area", "Additional cost"]
        ),
        hide_index=True,
        use_container_width=True,
        column_config={"Additional cost": st.column_config.NumberColumn(format="$%d")},
    )
    st.subheader("Upcoming payment dates")
    st.dataframe(
        upcoming_payments(data),
        hide_index=True,
        use_container_width=True,
        column_config={
            "due": st.column_config.NumberColumn("Remaining balance", format="$%d"),
            "committed": st.column_config.NumberColumn(format="$%d"),
            "paid": st.column_config.NumberColumn(format="$%d"),
        },
    )

elif page == "Vendors":
    st.markdown("""<style>
    .vendor-title {background:#171717;color:#fff;padding:12px 18px;text-align:center;letter-spacing:.16em;font:600 16px Manrope,sans-serif;border-bottom:4px solid #b38b32;}
    .vendor-band {background:#d7c395;color:#191919;padding:7px;text-align:center;letter-spacing:.12em;font:700 11px Manrope,sans-serif;}
    </style>""", unsafe_allow_html=True)
    st.markdown('<div class="vendor-title">VENDOR COMPARISON</div>', unsafe_allow_html=True)
    st.caption("Choose a category to compare the same details side by side. Edit vendors below and save to refresh the comparison.")
    if data.vendors.empty:
        st.info("Add and save a vendor below to start comparing.")
    else:
        category_options = sorted(data.vendors.category.dropna().astype(str).unique())
        selected_category = st.selectbox("Vendor category", category_options, key=f"comparison_category_{st.session_state.active_profile}")
        comparison = data.vendors[data.vendors.category.astype(str) == selected_category].copy().reset_index(drop=True)
        if len(comparison) == 1:
            st.info("Add another vendor in this category to compare options side by side.")
        st.markdown('<div class="vendor-band">SIDE-BY-SIDE COMPARISON</div>', unsafe_allow_html=True)
        selected = st.multiselect("Vendors to compare", list(range(len(comparison))), default=list(range(min(4, len(comparison)))),
                                  format_func=lambda i: str(comparison.iloc[i]["vendor"]), key=f"compare_selection_{st.session_state.active_profile}_{selected_category}")
        if selected:
            chosen = comparison.iloc[selected].copy()
            cols = st.columns(len(chosen))
            for col, (_, vendor) in zip(cols, chosen.iterrows()):
                with col:
                    st.markdown("**" + str(vendor["vendor"]).replace("<", "&lt;") + "**")
                    photo = str(vendor.get("photo_url", "") or "").strip()
                    if photo.startswith("https://"):
                        st.image(photo, use_column_width=True)
                    else:
                        st.caption("Add a photo URL in Edit vendors")
            matrix = {"DETAIL": ["Contact", "Quote", "Committed", "Paid", "Remaining balance", "Contract", "Next payment", "Rating", "Fit", "Notes"]}
            for n, (_, vendor) in enumerate(chosen.iterrows(), 1):
                key = f"{vendor['vendor']} ({n})"
                matrix[key] = [str(vendor.contact or "—"), f"${vendor.quote:,.2f}", f"${vendor.committed:,.2f}",
                               f"${vendor.paid:,.2f}", f"${vendor.committed - vendor.paid:,.2f}", str(vendor.contract),
                               str(vendor.next_payment or "—"), f"{vendor.rating:g} / 5", f"{vendor.fit:g} / 5", str(vendor.get("notes", "") or "—")]
            st.dataframe(pd.DataFrame(matrix), hide_index=True, use_container_width=True, height=390)
            st.caption("Remaining balance = committed minus paid. Quotes are estimates; scroll sideways to see more vendors.")
        else:
            st.info("Select one or more vendors to compare.")
    st.markdown('<div class="vendor-band">EDIT VENDORS</div>', unsafe_allow_html=True)
    st.caption("Add, edit, or remove vendors. Use a category such as Venue to compare similar options.")
    vendors = st.data_editor(
        data.vendors, hide_index=True, use_container_width=True, num_rows="dynamic",
        column_config={
            "vendor": st.column_config.TextColumn("Vendor", required=True),
            "category": st.column_config.TextColumn("Category", required=True),
            "quote": st.column_config.NumberColumn("Quote ($)", min_value=0, required=True, format="$%.2f"),
            "paid": st.column_config.NumberColumn("Paid ($)", min_value=0, required=True, format="$%.2f"),
            "committed": st.column_config.NumberColumn("Committed ($)", min_value=0, required=True, format="$%.2f"),
            "contract": st.column_config.SelectboxColumn("Contract", options=["Quote", "Signed", "Pending", "Not needed"], required=True),
            "next_payment": st.column_config.TextColumn("Next payment (YYYY-MM-DD)"),
            "rating": st.column_config.NumberColumn("Rating / 5", min_value=0.0, max_value=5.0, required=True),
            "fit": st.column_config.NumberColumn("Fit / 5", min_value=0, max_value=5, required=True),
            "contact": st.column_config.TextColumn("Contact"),
            "photo_url": st.column_config.TextColumn("Photo URL", help="Optional HTTPS link to a vendor photo."),
            "notes": st.column_config.TextColumn("Notes"),
        }, key=f"vendors_{st.session_state.active_profile}",
    )
    if st.button("Save vendor changes", type="primary"):
        required = ["vendor", "category", "quote", "paid", "committed", "contract", "rating", "fit"]
        dates = vendors.next_payment.fillna("").astype(str).str.strip()
        invalid_dates = dates.ne("") & pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce").isna()
        if vendors[required].isna().any().any() or vendors.vendor.fillna("").astype(str).str.strip().eq("").any() or vendors.category.fillna("").astype(str).str.strip().eq("").any() or invalid_dates.any():
            st.error("Fill in the required fields and use YYYY-MM-DD for payment dates.")
        else:
            vendors = vendors.copy()
            vendors["next_payment"] = dates
            vendors["contact"] = vendors.contact.fillna("")
            vendors["photo_url"] = vendors.photo_url.fillna("")
            vendors["notes"] = vendors.notes.fillna("")
            save_current_wedding(replace(data, vendors=vendors, paid=None))
            st.rerun()

elif page == "Guests & seating":
    st.markdown('<p class="eyebrow">GUESTS & SEATING</p>', unsafe_allow_html=True)
    st.title("Keep track of RSVPs, meals, and who should sit together.")
    a, b, c, d = st.columns(4)
    a.metric("CONFIRMED", attendance["confirmed"])
    b.metric("PENDING", attendance["pending"])
    c.metric("EXPECTED", attendance["expected"])
    d.metric("LIKELY RANGE", f"{attendance['low']}–{attendance['high']}")
    st.subheader("Guest list")
    guests = st.data_editor(
        data.guests,
        hide_index=True,
        use_container_width=True,
        num_rows="dynamic",
        key=f"guests_{st.session_state.active_profile}",
    )
    if st.button("Save guest changes"):
        updated = replace(data, guests=guests)
        save_current_wedding(updated)
        st.rerun()
    st.subheader("Suggested seating plan")
    st.dataframe(seating_plan(data.guests), hide_index=True, use_container_width=True)
    st.caption(
        "This is a starting point that keeps requested pairings together when possible. You should still review any relationship or family dynamics yourself."
    )

else:
    st.markdown(
        '<p class="eyebrow">GROUNDED PLANNING ASSISTANT</p>', unsafe_allow_html=True
    )
    st.title("Ask a question about the plan.")
    st.markdown(
        '<div class="assistant"><p>This assistant uses the wedding data shown in WeddingOps. Try asking: <b>What is due this month?</b>, <b>Can we add more guests?</b>, <b>What vendors still need a contract?</b>, or <b>How much budget is left?</b></p></div>',
        unsafe_allow_html=True,
    )
    question = st.text_input("Your question", "What payments are due this month?")
    if st.button("Ask WeddingOps ✦"):
        st.markdown(
            f'<div class="assistant"><p>{answer(question, data)}</p></div>',
            unsafe_allow_html=True,
        )

