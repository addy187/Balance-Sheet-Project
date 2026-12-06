import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from core_finance import (
    generate_balance_sheet, generate_income_statement,
    calculate_financial_ratios, calculate_profitability_ratios,
    calculate_financial_health_score, project_income_statement,
    project_balance_sheet, generate_cash_flow_statement,
    generate_growth_recommendations # NEW: Import the recommendation function
)

st.set_page_config(layout="wide", page_title="Financial Statement Analyzer")

# --- Custom CSS for Visual Enhancements (Light Theme) ---
st.markdown("""
<style>
    /* General Body and Background */
    body {
        background-color: #f0f2f6; /* Very light blue-gray */
        color: #333333; /* Dark gray for text */
        font-family: 'Inter', sans-serif;
    }
    .stApp {
        background-color: #f0f2f6; /* Apply to the main app container */
    }

    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #2c3e50; /* Darker blue-gray for headers */
        font-weight: 600; /* Semi-bold */
    }
    .css-10trblm { /* Target Streamlit's main header container */
        padding-top: 2rem;
        padding-bottom: 1rem;
    }

    /* Sidebar Styling */
    .css-1lcbmhc { /* Sidebar container */
        background-color: #ffffff; /* White background for sidebar */
        border-right: 1px solid #e0e0e0; /* Subtle border */
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); /* Soft shadow */
        border-radius: 0.75rem; /* Rounded corners */
        padding: 1.5rem;
        margin-right: 1.5rem; /* Space between sidebar and main content */
    }
    .stSlider > label, .stNumberInput > label {
        color: #4a4a4a; /* Slightly darker gray for input labels */
        font-weight: 500;
    }

    /* Input Fields */
    .stNumberInput input, .stTextInput input {
        border-radius: 0.5rem;
        border: 1px solid #d1d5db; /* Light gray border */
        padding: 0.5rem 0.75rem;
        background-color: #f9fafb; /* Very light input background */
    }
    .stSlider .st-bh { /* Slider track */
        background: #e0e0e0;
        border-radius: 0.5rem;
    }
    .stSlider .st-bg { /* Slider fill */
        background: #3498db; /* Blue fill */
        border-radius: 0.5rem;
    }
    .stSlider .st-bd { /* Slider thumb */
        background: #2980b9; /* Darker blue thumb */
        border-radius: 50%;
        border: 2px solid #ffffff;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(to right, #3498db, #2980b9); /* Blue gradient */
        color: white;
        border-radius: 0.75rem; /* More rounded */
        border: none;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease-in-out;
    }
    .stButton > button:hover {
        background: linear-gradient(to right, #2980b9, #3498db); /* Reverse gradient on hover */
        box-shadow: 0 6px 8px rgba(0, 0, 0, 0.15);
        transform: translateY(-2px);
    }
    .stDownloadButton > button {
        background: linear-gradient(to right, #2ecc71, #27ae60); /* Green gradient */
        color: white;
        border-radius: 0.5rem;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 500;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
        transition: all 0.2s ease-in-out;
        margin-top: 0.5rem; /* Space below table */
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(to right, #27ae60, #2ecc71);
        box-shadow: 0 3px 5px rgba(0, 0, 0, 0.1);
        transform: translateY(-1px);
    }

    /* DataFrames (Tables) */
    .stDataFrame {
        border-radius: 0.75rem; /* Rounded corners for the entire dataframe container */
        overflow: hidden; /* Ensures content respects border-radius */
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.08); /* Soft shadow */
    }
    .dataframe { /* Target the actual pandas dataframe table */
        width: 100%;
        border-collapse: collapse;
    }
    .dataframe th {
        background-color: #eaf2f8; /* Light blue header */
        color: #333333;
        font-weight: 600;
        padding: 12px 15px;
        text-align: left;
        border-bottom: 2px solid #d1e0ed; /* Slightly darker border */
    }
    .dataframe td {
        padding: 10px 15px;
        border-bottom: 1px solid #f0f0f0; /* Very light border between rows */
        background-color: #ffffff;
    }
    .dataframe tbody tr:nth-child(even) td {
        background-color: #f8fbfd; /* Alternate row color */
    }
    .dataframe tbody tr:hover td {
        background-color: #e6f7ff; /* Light blue on hover */
    }
    /* Specific styling for total rows in DataFrames */
    .dataframe tr:has(td:first-child[data-row-key*="TOTAL"]) td,
    .dataframe tr:has(td:first-child[data-row-key*="Total"]) td {
        font-weight: bold;
        background-color: #dbe9f5 !important; /* Slightly darker blue for totals */
        color: #2c3e50;
    }

    /* Info/Warning Messages */
    .stAlert {
        border-radius: 0.75rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    .stAlert > div { /* Inner div of the alert */
        border-radius: 0.75rem;
    }

    /* Expanders */
    .streamlit-expanderHeader {
        background-color: #f8f8f8; /* Light gray for expander headers */
        border-radius: 0.75rem;
        padding: 0.75rem 1rem;
        border: 1px solid #e0e0e0;
        font-weight: 500;
        color: #333333;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        margin-bottom: 0.5rem; /* Space between expanders */
    }
    .streamlit-expanderContent {
        background-color: #ffffff; /* White background for content */
        border-bottom-left-radius: 0.75rem;
        border-bottom-right-radius: 0.75rem;
        border: 1px solid #e0e0e0;
        border-top: none;
        padding: 1rem;
        margin-top: -0.5rem; /* Overlap with header border */
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    .streamlit-expander > div > div { /* Fix for expander content margin */
        margin-bottom: 1rem;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px; /* Space between tabs */
    }
    .stTabs [data-baseweb="tab"] {
        height: 40px;
        width: 150px; /* Fixed width for tabs */
        background-color: #e6e6e6; /* Light gray for inactive tabs */
        border-radius: 0.5rem 0.5rem 0 0; /* Rounded top corners */
        padding: 0px 10px;
        gap: 10px;
        flex-direction: row;
        border: 1px solid #ccc;
        border-bottom: none;
        transition: all 0.2s ease-in-out;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff; /* White for active tab */
        border-bottom: none;
        border-top: 3px solid #3498db; /* Blue top border for active tab */
        color: #3498db; /* Blue text for active tab */
        font-weight: 600;
        box-shadow: 0 -2px 5px rgba(0,0,0,0.05);
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #f0f0f0; /* Lighter gray on hover */
    }
    .stTabs [aria-selected="true"]:hover {
        background-color: #ffffff; /* No change on hover for active */
    }
    .stTabs [data-baseweb="tab"] > div[data-testid="stMarkdownContainer"] > p {
        font-size: 1rem;
        font-weight: 500;
    }

    /* Horizontal Rule / Divider */
    hr {
        border-top: 2px solid #e0e0e0;
        margin: 2rem 0;
    }

    /* Info Note at the bottom */
    .stAlert.st-ce.st-cf.st-cg.st-ch.st-ci.st-cl.st-cm.st-cn.st-co.st-cp { /* Target the specific info alert */
        background-color: #e8f5fd; /* Lighter blue for info box */
        color: #2196f3;
        border-left-color: #2196f3;
        border-radius: 0.75rem;
    }

    /* Footer Styling */
    .footer {
        text-align: center;
        padding: 2rem 0;
        margin-top: 3rem;
        border-top: 1px solid #e0e0e0;
        color: #6c757d; /* Muted gray for footer text */
        font-size: 0.9rem;
    }
    .footer strong {
        color: #333333; /* Darker for name */
    }
</style>
""", unsafe_allow_html=True)


# --- Sidebar for Inputs ---
st.sidebar.header("Current Period Financial Inputs (Year 0)")

# Input for Balance Sheet - Organized with expanders
st.sidebar.subheader("Balance Sheet Breakdown")
with st.sidebar.expander("Current Assets", expanded=True):
    cash_y0 = st.number_input("Cash:", value=500000.0, step=1000.0, key="cash_y0_sidebar")
    accounts_receivable_y0 = st.number_input("Accounts Receivable:", value=300000.0, step=1000.0, key="ar_y0_sidebar")
    inventory_y0 = st.number_input("Inventory:", value=200000.0, step=1000.0, key="inv_y0_sidebar")
    prepaid_expenses_y0 = st.number_input("Prepaid Expenses:", value=50000.0, step=1000.0, key="ppe_curr_y0_sidebar")
with st.sidebar.expander("Non-Current Assets"):
    property_plant_equipment_y0 = st.number_input("Property, Plant & Equipment (PPE):", value=1500000.0, step=1000.0, key="ppe_y0_sidebar")
    long_term_investments_y0 = st.number_input("Long-term Investments:", value=400000.0, step=1000.0, key="lti_y0_sidebar")

with st.sidebar.expander("Current Liabilities", expanded=True):
    accounts_payable_y0 = st.number_input("Accounts Payable:", value=150000.0, step=1000.0, key="ap_y0_sidebar")
    short_term_loans_y0 = st.number_input("Short-term Loans:", value=100000.0, step=1000.0, key="stl_y0_sidebar")
    deferred_revenue_y0 = st.number_input("Deferred Revenue:", value=50000.0, step=1000.0, key="dr_y0_sidebar")
with st.sidebar.expander("Long-Term Liabilities & Equity"):
    long_term_debt_y0 = st.number_input("Long-term Debt:", value=600000.0, step=1000.0, key="ltd_y0_sidebar")
    common_stock_y0 = st.number_input("Common Stock:", value=1000000.0, step=1000.0, key="cs_y0_sidebar")
    retained_earnings_y0 = st.number_input("Retained Earnings:", value=1050000.0, step=1000.0, key="re_y0_sidebar")

# Input for Income Statement
st.sidebar.subheader("Income Statement Inputs (Current Year)")
revenue_y0 = st.sidebar.number_input("Revenue:", value=2000000.0, step=1000.0, key="rev_y0")
cost_of_goods_sold_y0 = st.sidebar.number_input("Cost of Goods Sold (COGS):", value=800000.0, step=1000.0, key="cogs_y0")
operating_expenses_y0 = st.sidebar.number_input("Operating Expenses:", value=500000.0, step=1000.0, key="opex_y0")
interest_expense_y0 = st.sidebar.number_input("Interest Expense:", value=30000.0, step=1000.0, key="int_exp_y0")
tax_rate_pct_y0 = st.sidebar.slider("Tax Rate (%)", min_value=0.0, max_value=50.0, value=25.0, step=0.5, key="tax_rate_y0")

# --- Global Projection Parameters (Rates common to all scenarios unless overridden) ---
st.sidebar.header("Global Projection Parameters")
num_periods = st.sidebar.slider("Number of Projection Periods (Years)", min_value=1, max_value=10, value=3, key="num_periods")
cogs_as_pct_revenue = st.sidebar.slider("COGS as % of Revenue", min_value=10.0, max_value=90.0, value=40.0, step=0.1, key="cogs_pct")
opex_as_pct_revenue = st.sidebar.slider("Operating Expenses as % of Revenue", min_value=5.0, max_value=50.0, value=25.0, step=0.1, key="opex_pct")
interest_as_pct_of_prev_long_term_debt = st.sidebar.slider("Interest as % of Prev. Long-term Debt", min_value=0.0, max_value=20.0, value=5.0, step=0.1, key="int_ltd_pct")
depreciation_rate_pct = st.sidebar.slider("Depreciation Rate for PPE (%)", min_value=0.0, max_value=20.0, value=10.0, step=0.1, key="dep_pct")
equity_growth_rate_pct = st.sidebar.slider("Common Stock Growth Rate (%)", min_value=-10.0, max_value=20.0, value=2.0, step=0.1, key="equity_growth_pct")
# NEW: Dividend Payout Ratio
dividend_payout_ratio_pct = st.sidebar.slider("Dividend Payout Ratio (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1, key="dividend_payout_pct")


# --- Scenario Specific Inputs ---
st.sidebar.header("Scenario-Specific Projection Rates")

scenario_params = {}

with st.sidebar.expander("Base Case", expanded=True):
    scenario_params['Base Case'] = {
        'revenue_growth': st.slider("Revenue Growth Rate (%)", min_value=-10.0, max_value=30.0, value=5.0, step=0.1, key="rev_growth_base"),
        'asset_growth': st.slider("Asset Growth Rate (%) (General)", min_value=-10.0, max_value=20.0, value=5.0, step=0.1, key="asset_growth_base"),
        'liability_growth': st.slider("Liability Growth Rate (%) (General)", min_value=-10.0, max_value=20.0, value=5.0, step=0.1, key="liab_growth_base")
    }

with st.sidebar.expander("Optimistic Case"):
    scenario_params['Optimistic Case'] = {
        'revenue_growth': st.slider("Revenue Growth Rate (%)", min_value=-10.0, max_value=30.0, value=10.0, step=0.1, key="rev_growth_opt"),
        'asset_growth': st.slider("Asset Growth Rate (%) (General)", min_value=-10.0, max_value=20.0, value=7.0, step=0.1, key="asset_growth_opt"),
        'liability_growth': st.slider("Liability Growth Rate (%) (General)", min_value=-10.0, max_value=20.0, value=3.0, step=0.1, key="liab_growth_opt")
    }

with st.sidebar.expander("Pessimistic Case"):
    scenario_params['Pessimistic Case'] = {
        'revenue_growth': st.slider("Revenue Growth Rate (%)", min_value=-10.0, max_value=30.0, value=0.0, step=0.1, key="rev_growth_pess"),
        'asset_growth': st.slider("Asset Growth Rate (%) (General)", min_value=-10.0, max_value=20.0, value=3.0, step=0.1, key="asset_growth_pess"),
        'liability_growth': st.slider("Liability Growth Rate (%) (General)", min_value=-10.0, max_value=20.0, value=7.0, step=0.1, key="liab_growth_pess")
    }

# --- Main Content Area ---
st.title("Financial Statement Analysis & Projection Tool")
st.markdown("""
Welcome to the Financial Statement Analyzer! This tool allows you to:
- Input current period (Year 0) financial data.
- Project Income Statements, Balance Sheets, and Cash Flow Statements for multiple future periods.
- Perform scenario analysis by adjusting key growth drivers.
- Visualize financial trends with interactive charts.
- Download generated financial statements for your analysis.
""")
st.divider() # Visual separator

# Generate current period statements (Year 0) - These are common for all scenarios
st.header("Current Period Financial Statements (Year 0)")
current_bs = generate_balance_sheet(
    cash_y0, accounts_receivable_y0, inventory_y0, prepaid_expenses_y0,
    property_plant_equipment_y0, long_term_investments_y0,
    accounts_payable_y0, short_term_loans_y0, deferred_revenue_y0,
    long_term_debt_y0, common_stock_y0, retained_earnings_y0
)
current_is_df_single = generate_income_statement(
    revenue_y0, cost_of_goods_sold_y0, operating_expenses_y0, interest_expense_y0, tax_rate_pct_y0
)

# Use columns for a cleaner side-by-side display of current statements
col1, col2 = st.columns(2)

with col1:
    st.subheader("Balance Sheet")
    if current_bs is not None:
        st.dataframe(current_bs.style.format("${:,.2f}"))
    else:
        st.warning("Current Balance Sheet is out of balance! Please adjust inputs.")
        total_assets_calc = sum([cash_y0, accounts_receivable_y0, inventory_y0, prepaid_expenses_y0, property_plant_equipment_y0, long_term_investments_y0])
        total_liabilities_equity_calc = sum([accounts_payable_y0, short_term_loans_y0, deferred_revenue_y0, long_term_debt_y0, common_stock_y0, retained_earnings_y0])
        st.info(f"Total Assets: ${total_assets_calc:,.2f}")
        st.info(f"Total Liabilities & Equity: ${total_liabilities_equity_calc:,.2f}")

with col2:
    st.subheader("Income Statement")
    if current_is_df_single is not None:
        st.dataframe(current_is_df_single.style.format("${:,.2f}"))
    else:
        st.warning("Failed to generate Current Income Statement.")

st.divider() # Visual separator


# --- Financial Ratios and Health Score for Current Period ---
st.header("Current Period Financial Analysis")
current_ratios = {}
current_profitability_ratios = {}
current_all_ratios = {}
current_health_score_data = {}

if current_bs is not None and current_is_df_single is not None:
    current_ratios = calculate_financial_ratios(current_bs)
    current_profitability_ratios = calculate_profitability_ratios(current_is_df_single, current_bs)
    
    current_all_ratios = {**current_ratios, **current_profitability_ratios}

    if current_all_ratios:
        st.subheader("Key Financial Ratios")
        ratios_df = pd.DataFrame.from_dict(current_all_ratios, orient='index', columns=['Value'])
        st.dataframe(ratios_df.style.format("{:,.2f}"))

        with st.expander("Understanding Financial Ratios"):
            st.markdown("""
            **Liquidity Ratios:**
            - **Current Ratio:** Measures a company's ability to pay short-term obligations (Current Assets / Current Liabilities). A ratio of 1.5-2.0 is often considered healthy.
            - **Quick Ratio (Acid-Test Ratio):** Similar to current ratio but excludes inventory (which can be hard to liquidate quickly). (Current Assets - Inventory) / Current Liabilities. A ratio above 1.0 is generally good.

            **Solvency Ratios:**
            - **Debt-to-Equity Ratio:** Indicates the proportion of equity and debt used to finance a company's assets (Total Debt / Total Equity). Lower ratios are generally preferred, indicating less reliance on debt.

            **Profitability Ratios:**
            - **Gross Profit Margin:** Measures the percentage of revenue left after deducting COGS (Gross Profit / Revenue). Higher is better.
            - **Net Profit Margin:** The percentage of revenue left after all expenses, including taxes (Net Income / Revenue). Higher is better.
            - **Return on Assets (ROA):** How efficiently a company uses its assets to generate earnings (Net Income / Total Assets). Higher is better.
            - **Return on Equity (ROE):** The return generated on shareholders' investments (Net Income / Total Equity). Higher is better.
            """)

        current_health_score_data = calculate_financial_health_score(current_all_ratios)
        if current_health_score_data:
            st.subheader("Financial Health Score")
            st.write(f"**Overall Health Score: {current_health_score_data['overall_percentage']:.2f}/100**")
            
            with st.expander("Individual Ratio Scores (out of 10)"):
                individual_scores_df = pd.DataFrame.from_dict(current_health_score_data['individual_scores'], orient='index', columns=['Score'])
                st.dataframe(individual_scores_df)
            with st.expander("Understanding the Health Score"):
                st.markdown("""
                This score provides a quick snapshot of the company's financial health based on a weighted average of the key ratios.
                - **Scores closer to 100** indicate stronger financial health.
                - **Scores below 50** might signal areas of concern.
                - The individual ratio scores show which specific areas (e.g., liquidity, profitability) are contributing positively or negatively to the overall score.
                """)
        else:
            st.warning("Could not calculate financial health score. Ratios might be missing.")
    else:
        st.warning("Could not calculate financial ratios.")
else:
    st.warning("Cannot calculate ratios or health score due to incomplete or imbalanced current statements.")

st.divider() # Visual separator

# --- Scenario Analysis and Projections ---
st.header("Scenario Analysis & Projections")

# Dictionary to store results for each scenario
scenario_results = {}
scenario_summary_data = []

# Loop through each scenario, run projections, and store results
for scenario_name, params in scenario_params.items():
    with st.spinner(f"Calculating {scenario_name} projections..."):
        # Project Income Statement for the current scenario
        projected_is_df_full, projected_net_incomes, projected_depreciations = project_income_statement(
            revenue_y0, cost_of_goods_sold_y0, operating_expenses_y0, interest_expense_y0, tax_rate_pct_y0,
            num_periods,
            params['revenue_growth'], cogs_as_pct_revenue, # Use scenario-specific revenue growth
            opex_as_pct_revenue,
            interest_as_pct_of_prev_long_term_debt,
            depreciation_rate_pct,
            property_plant_equipment_y0, long_term_debt_y0,
            params['asset_growth'], params['liability_growth'] # Use scenario-specific asset/liability growth
        )

        # Project Balance Sheet for the current scenario
        projected_bs_dfs_dict, projected_long_term_debts, projected_dividends_paid = project_balance_sheet(
            cash_y0, accounts_receivable_y0, inventory_y0, prepaid_expenses_y0,
            property_plant_equipment_y0, long_term_investments_y0,
            accounts_payable_y0, short_term_loans_y0, deferred_revenue_y0,
            long_term_debt_y0, common_stock_y0, retained_earnings_y0,
            num_periods, params['asset_growth'], params['liability_growth'], # Use scenario-specific growth
            equity_growth_rate_pct, projected_net_incomes, depreciation_rate_pct,
            dividend_payout_ratio_pct # NEW: Pass dividend payout ratio
        )

        # Calculate Cash Flow Statements for the current scenario
        projected_cfs_dfs_dict = {}
        prev_bs_for_cfs = current_bs # Start with Year 0 BS for CFS calculation

        if projected_bs_dfs_dict is not None and not projected_is_df_full.empty:
            for i in range(1, num_periods + 1):
                bs_for_this_year = projected_bs_dfs_dict[f'Year {i}']
                is_series_for_cfs = projected_is_df_full[f'Year {i}']
                depreciation_for_this_year = projected_depreciations[i]
                dividends_for_this_year_cfs = projected_dividends_paid[i] # NEW: Get dividends for CFS

                cfs_for_this_year = generate_cash_flow_statement(
                    prev_bs_for_cfs, bs_for_this_year, is_series_for_cfs, depreciation_for_this_year,
                    dividends_for_this_year_cfs # NEW: Pass dividends
                )
                if cfs_for_this_year is not None:
                    projected_cfs_dfs_dict[f'Year {i}'] = cfs_for_this_year
                prev_bs_for_cfs = bs_for_this_year # Update for next iteration

            # Store results for this scenario
            scenario_results[scenario_name] = {
                'is': projected_is_df_full,
                'bs': projected_bs_dfs_dict,
                'cfs': projected_cfs_dfs_dict,
                'net_incomes': projected_net_incomes,
                'depreciations': projected_depreciations,
                'dividends_paid': projected_dividends_paid # Store dividends for potential future use
            }

            # Add to summary data (e.g., final year Net Income, Total Assets, Cash)
            final_year = f'Year {num_periods}'
            if final_year in projected_is_df_full.columns and final_year in projected_bs_dfs_dict:
                final_net_income = projected_is_df_full.loc['Net Income', final_year]
                final_total_assets = projected_bs_dfs_dict[final_year].loc['TOTAL ASSETS', 'Amount']
                final_cash = projected_bs_dfs_dict[final_year].loc['Cash', 'Amount']
                
                # Calculate health score for the final year of this scenario
                final_ratios = calculate_financial_ratios(projected_bs_dfs_dict[final_year])
                final_profitability_ratios = calculate_profitability_ratios(projected_is_df_full[final_year], projected_bs_dfs_dict[final_year])
                final_all_ratios = {**final_ratios, **final_profitability_ratios}
                final_health_score_data = calculate_financial_health_score(final_all_ratios) # Get full health score data
                final_health_score_pct = final_health_score_data['overall_percentage'] if final_health_score_data else 0


                scenario_summary_data.append({
                    'Scenario': scenario_name,
                    'Final Year Net Income': final_net_income,
                    'Final Year Total Assets': final_total_assets,
                    'Final Year Cash Balance': final_cash,
                    'Final Year Health Score (%)': final_health_score_pct,
                    'Final Health Score Data': final_health_score_data # Store full data for recommendations
                })
        else:
            st.error(f"Could not complete projections for {scenario_name}. Please check inputs.")


# --- Display Scenario Summary ---
if scenario_summary_data:
    st.subheader("Scenario Summary Comparison")
    summary_df = pd.DataFrame(scenario_summary_data)
    # Drop the 'Final Health Score Data' column for display, but keep it in the underlying data
    st.dataframe(summary_df.drop(columns=['Final Health Score Data']).style.format({
        'Final Year Net Income': "${:,.2f}",
        'Final Year Total Assets': "${:,.2f}",
        'Final Year Cash Balance': "${:,.2f}",
        'Final Year Health Score (%)': "{:,.2f}"
    }))

    # --- Select Scenario to View Detailed Reports ---
    st.subheader("View Detailed Scenario Reports")
    # Get the list of scenario names for the selectbox
    scenario_names = [s['Scenario'] for s in scenario_summary_data]
    selected_scenario = st.selectbox("Select Scenario to view detailed reports:", scenario_names)

    if selected_scenario:
        # Retrieve results for the selected scenario
        selected_scenario_data = next((s for s in scenario_summary_data if s['Scenario'] == selected_scenario), None)
        
        if selected_scenario_data:
            selected_is_df_full = scenario_results[selected_scenario]['is']
            selected_bs_dfs_dict = scenario_results[selected_scenario]['bs']
            selected_cfs_dfs_dict = scenario_results[selected_scenario]['cfs']
            
            # Extract current and final net income for recommendations
            current_net_income_for_rec = current_is_df_single.loc['Net Income', 'Amount']
            final_projected_net_income_for_rec = selected_is_df_full.loc['Net Income', f'Year {num_periods}']
            
            # Extract final health score data for recommendations
            final_health_score_data_for_rec = selected_scenario_data['Final Health Score Data']

            st.markdown(f"### Detailed Reports for {selected_scenario}")

            # Generate tabs for each projected period for the selected scenario
            tab_titles = [f"Year {i}" for i in range(num_periods + 1)]
            tabs = st.tabs(tab_titles)

            for i, tab in enumerate(tabs):
                with tab:
                    st.subheader(f"Financial Statements - Year {i}")

                    # Display Income Statement
                    st.markdown("##### Income Statement")
                    current_is_for_display = selected_is_df_full[f'Year {i}'].to_frame()
                    st.dataframe(current_is_for_display.style.format("${:,.2f}"))
                    csv_is = current_is_for_display.to_csv(index=True).encode('utf-8')
                    st.download_button(
                        label="Download Income Statement (CSV)",
                        data=csv_is,
                        file_name=f"{selected_scenario}_Year_{i}_Income_Statement.csv",
                        mime="text/csv",
                        key=f"download_is_{selected_scenario}_{i}"
                    )


                    # Display Balance Sheet
                    st.markdown("##### Balance Sheet")
                    bs_for_this_year = selected_bs_dfs_dict.get(f'Year {i}')
                    if bs_for_this_year is not None:
                        st.dataframe(bs_for_this_year.style.format("${:,.2f}"))
                        csv_bs = bs_for_this_year.to_csv(index=True).encode('utf-8')
                        st.download_button(
                            label="Download Balance Sheet (CSV)",
                            data=csv_bs,
                            file_name=f"{selected_scenario}_Year_{i}_Balance_Sheet.csv",
                            mime="text/csv",
                            key=f"download_bs_{selected_scenario}_{i}"
                        )
                    else:
                        st.warning(f"Balance Sheet for Year {i} is out of balance. Further analysis for this year might be inaccurate.")
                    
                    # Display Cash Flow Statement (from Year 1 onwards)
                    if i > 0:
                        st.markdown("##### Cash Flow Statement (Indirect Method)")
                        cfs_for_this_year = selected_cfs_dfs_dict.get(f'Year {i}')
                        if cfs_for_this_year is not None:
                            st.dataframe(cfs_for_this_year.style.format("${:,.2f}"))
                            csv_cfs = cfs_for_this_year.to_csv(index=True).encode('utf-8')
                            st.download_button(
                                label="Download Cash Flow Statement (CSV)",
                                data=csv_cfs,
                                file_name=f"{selected_scenario}_Year_{i}_Cash_Flow_Statement.csv",
                                mime="text/csv",
                                key=f"download_cfs_{selected_scenario}_{i}"
                            )
                        else:
                            st.warning(f"Could not generate Cash Flow Statement for Year {i} in {selected_scenario}.")

                    # Display Ratios
                    st.markdown("##### Key Financial Ratios")
                    is_for_ratios = selected_is_df_full[f'Year {i}']
                    bs_for_ratios = selected_bs_dfs_dict.get(f'Year {i}')
                    
                    if bs_for_ratios is not None and not is_for_ratios.empty:
                        ratios_proj = calculate_financial_ratios(bs_for_ratios)
                        profitability_ratios_proj = calculate_profitability_ratios(is_for_ratios, bs_for_ratios)
                        all_ratios_proj = {**ratios_proj, **profitability_ratios_proj}

                        if all_ratios_proj:
                            ratios_df_proj = pd.DataFrame.from_dict(all_ratios_proj, orient='index', columns=['Value'])
                            st.dataframe(ratios_df_proj.style.format("{:,.2f}"))
                            
                            health_score_data_proj = calculate_financial_health_score(all_ratios_proj)
                            if health_score_data_proj:
                                st.markdown("##### Financial Health Score")
                                st.write(f"**Overall Health Score: {health_score_data_proj['overall_percentage']:.2f}/100**")
                        else:
                            st.info(f"No ratios to display for Year {i} in {selected_scenario}.")
                    else:
                        st.warning(f"Cannot calculate ratios for Year {i} in {selected_scenario} due to missing or imbalanced statements.")

            # --- Projected Financial Trends (Visualizations for Selected Scenario) ---
            st.header(f"Projected Financial Trends for {selected_scenario}")

            # Prepare data for plotting
            years = [f"Year {i}" for i in range(num_periods + 1)]

            # Extract Income Statement metrics for selected scenario
            selected_projected_revenue_values = [selected_is_df_full.loc['Revenue', year] for year in years]
            selected_projected_net_income_values = [selected_is_df_full.loc['Net Income', year] for year in years]

            # Extract Balance Sheet metrics for selected scenario
            selected_projected_total_assets_values = []
            selected_projected_total_liabilities_equity_values = []
            selected_projected_cash_values = []

            for year in years:
                bs_df = selected_bs_dfs_dict.get(year) # Use .get() for safer access
                if bs_df is not None:
                    selected_projected_total_assets_values.append(bs_df.loc['TOTAL ASSETS', 'Amount'])
                    selected_projected_total_liabilities_equity_values.append(bs_df.loc['TOTAL LIABILITIES & EQUITY', 'Amount'])
                    selected_projected_cash_values.append(bs_df.loc['Cash', 'Amount'])
                else:
                    selected_projected_total_assets_values.append(0)
                    selected_projected_total_liabilities_equity_values.append(0)
                    selected_projected_cash_values.append(0)

            # Plot Revenue and Net Income
            fig_income = go.Figure()
            fig_income.add_trace(go.Scatter(x=years, y=selected_projected_revenue_values, mode='lines+markers', name='Revenue', line=dict(color='#3498db'))) # Blue
            fig_income.add_trace(go.Scatter(x=years, y=selected_projected_net_income_values, mode='lines+markers', name='Net Income', line=dict(color='#2ecc71'))) # Green
            fig_income.update_layout(
                title=f'Projected Income Statement Trends ({selected_scenario})',
                xaxis_title='Year',
                yaxis_title='Amount ($)',
                hovermode="x unified",
                plot_bgcolor='rgba(0,0,0,0)', # Transparent background
                paper_bgcolor='rgba(0,0,0,0)', # Transparent background
                font=dict(family="Inter", color="#333333"),
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig_income, use_container_width=True)

            # Plot Total Assets, Total Liabilities & Equity
            fig_balance = go.Figure()
            fig_balance.add_trace(go.Scatter(x=years, y=selected_projected_total_assets_values, mode='lines+markers', name='Total Assets', line=dict(color='#9b59b6'))) # Purple
            fig_balance.add_trace(go.Scatter(x=years, y=selected_projected_total_liabilities_equity_values, mode='lines+markers', name='Total Liabilities & Equity', line=dict(color='#e74c3c'))) # Red
            fig_balance.update_layout(
                title=f'Projected Balance Sheet Trends ({selected_scenario})',
                xaxis_title='Year',
                yaxis_title='Amount ($)',
                hovermode="x unified",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter", color="#333333"),
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig_balance, use_container_width=True)

            # Plot Cash Balance
            fig_cash = go.Figure()
            fig_cash.add_trace(go.Scatter(x=years, y=selected_projected_cash_values, mode='lines+markers', name='Cash Balance', line=dict(color='#f39c12'))) # Orange
            fig_cash.update_layout(
                title=f'Projected Cash Balance ({selected_scenario})',
                xaxis_title='Year',
                yaxis_title='Amount ($)',
                hovermode="x unified",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter", color="#333333"),
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig_cash, use_container_width=True)
        else:
            st.warning(f"No detailed data available for {selected_scenario}.")
    else:
        st.info("Select a scenario above to view its detailed reports and charts.")

st.divider() # Visual separator

# --- Growth Recommendations Section ---
st.header("Growth Recommendations")
if selected_scenario and current_health_score_data and selected_scenario_data:
    recommendations = generate_growth_recommendations(
        current_health_score_data,
        selected_scenario_data['Final Health Score Data'],
        current_is_df_single.loc['Net Income', 'Amount'],
        selected_is_df_full.loc['Net Income', f'Year {num_periods}'],
        num_periods
    )
    with st.expander(f"View Recommendations for {selected_scenario}", expanded=True):
        for rec in recommendations:
            st.markdown(rec)
else:
    st.info("Select a scenario above to generate growth recommendations.")

st.info("Note: The projection model uses simplified growth assumptions for balance sheet items and does not include detailed CapEx or working capital management, which are crucial for advanced financial modeling.")

# --- Footer ---
st.markdown(
    """
    <div class="footer">
        <hr style="border-top: 1px solid #e0e0e0; margin-bottom: 1rem;">
        <p>Thank you for using the Financial Analysis & Projection Tool!</p>
        <p>&copy; 2024. All rights reserved.</p>
        <p>Best regards,</p>
        <p><strong>Aditya Garg</strong></p>
        <p>Punjab Engineering College</p>
    </div>
    """,
    unsafe_allow_html=True
)