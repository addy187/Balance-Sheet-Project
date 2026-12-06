import pandas as pd
import traceback # Added for more detailed error logging

def generate_balance_sheet(cash, accounts_receivable, inventory, prepaid_expenses,
                           property_plant_equipment, long_term_investments,
                           accounts_payable, short_term_loans, deferred_revenue,
                           long_term_debt, common_stock, retained_earnings):
    """
    Generates a DataFrame representing a balance sheet.
    Performs a basic check for balance (Assets = Liabilities + Equity).
    Returns None if an imbalance is detected.
    """
    current_assets = cash + accounts_receivable + inventory + prepaid_expenses
    non_current_assets = property_plant_equipment + long_term_investments
    total_assets = current_assets + non_current_assets

    current_liabilities = accounts_payable + short_term_loans + deferred_revenue
    non_current_liabilities = long_term_debt
    total_liabilities = current_liabilities + non_current_liabilities

    total_equity = common_stock + retained_earnings

    # Check for balance with a small tolerance
    if abs(total_assets - (total_liabilities + total_equity)) > 1.0: # Tolerance of 1.0 for practical purposes
        return None # Return None if not balanced to prevent misleading analysis

    data = {
        'Category': [
            'Current Assets', 'Cash', 'Accounts Receivable', 'Inventory', 'Prepaid Expenses',
            'Non-Current Assets', 'Property, Plant & Equipment', 'Long-term Investments',
            'TOTAL ASSETS',
            'Current Liabilities', 'Accounts Payable', 'Short-term Loans', 'Deferred Revenue',
            'Non-Current Liabilities', 'Long-term Debt',
            'TOTAL LIABILITIES',
            'Equity', 'Common Stock', 'Retained Earnings',
            'TOTAL EQUITY',
            'TOTAL LIABILITIES & EQUITY'
        ],
        'Amount': [
            current_assets, cash, accounts_receivable, inventory, prepaid_expenses,
            non_current_assets, property_plant_equipment, long_term_investments,
            total_assets,
            current_liabilities, accounts_payable, short_term_loans, deferred_revenue,
            non_current_liabilities, long_term_debt,
            total_liabilities,
            total_equity, common_stock, retained_earnings,
            total_equity,
            total_liabilities + total_equity # Should be equal to Total Assets
        ]
    }
    df = pd.DataFrame(data)
    df.set_index('Category', inplace=True)
    return df

def generate_income_statement(revenue, cost_of_goods_sold, operating_expenses, interest_expense, tax_rate_pct):
    """
    Generates a DataFrame representing an income statement.
    """
    gross_profit = revenue - cost_of_goods_sold
    ebit = gross_profit - operating_expenses
    earnings_before_tax = ebit - interest_expense
    taxes = earnings_before_tax * (tax_rate_pct / 100) if earnings_before_tax > 0 else 0 # Taxes only on positive EBT
    net_income = earnings_before_tax - taxes

    data = {
        'Category': [
            'Revenue',
            'Cost of Goods Sold',
            'Gross Profit',
            'Operating Expenses',
            'EBIT (Earnings Before Interest & Taxes)',
            'Interest Expense',
            'Earnings Before Tax',
            f'Taxes ({tax_rate_pct:.1f}%)',
            'Net Income'
        ],
        'Amount': [
            revenue,
            cost_of_goods_sold,
            gross_profit,
            operating_expenses,
            ebit,
            interest_expense,
            earnings_before_tax,
            taxes,
            net_income
        ]
    }
    df = pd.DataFrame(data)
    df.set_index('Category', inplace=True)
    return df

def calculate_financial_ratios(balance_sheet_df):
    """
    Calculates key financial ratios from a balance sheet DataFrame.
    Returns a dictionary of ratios.
    """
    if balance_sheet_df is None:
        return {}

    ratios = {}
    try:
        # Liquidity Ratios
        current_assets = balance_sheet_df.loc['Current Assets', 'Amount']
        current_liabilities = balance_sheet_df.loc['Current Liabilities', 'Amount']
        cash = balance_sheet_df.loc['Cash', 'Amount']
        accounts_receivable = balance_sheet_df.loc['Accounts Receivable', 'Amount']
        # inventory = balance_sheet_df.loc['Inventory', 'Amount'] # Not used in Quick Ratio as initially written

        if current_liabilities > 0:
            ratios['Current Ratio'] = current_assets / current_liabilities
            ratios['Quick Ratio'] = (cash + accounts_receivable) / current_liabilities
        else: # Handle zero liabilities for ratios where it's the denominator
            ratios['Current Ratio'] = float('inf') if current_assets > 0 else 0.0
            ratios['Quick Ratio'] = float('inf') if (cash + accounts_receivable) > 0 else 0.0


        # Solvency Ratios
        total_liabilities = balance_sheet_df.loc['TOTAL LIABILITIES', 'Amount']
        total_equity = balance_sheet_df.loc['TOTAL EQUITY', 'Amount']
        total_assets = balance_sheet_df.loc['TOTAL ASSETS', 'Amount']
        # long_term_debt = balance_sheet_df.loc['Long-term Debt', 'Amount'] # Not directly used for these ratios, but good to have.

        if total_equity > 0:
            ratios['Debt-to-Equity Ratio'] = total_liabilities / total_equity
        else:
            ratios['Debt-to-Equity Ratio'] = float('inf') # Infinite if no equity or negative equity

        if total_assets > 0:
            ratios['Debt-to-Assets Ratio'] = total_liabilities / total_assets
            ratios['Equity Multiplier'] = total_assets / total_equity if total_equity > 0 else float('inf')
        else:
            ratios['Debt-to-Assets Ratio'] = 0.0
            ratios['Equity Multiplier'] = 0.0


    except KeyError as e:
        print(f"Missing key in balance sheet for ratio calculation: {e}")
        return {} # Return empty if essential keys are missing
    except ZeroDivisionError:
        print("Zero division occurred during ratio calculation (e.g., zero liabilities/equity).")
        # Specific zero division cases handled by if/else for specific ratios.
        return ratios # Return partially calculated ratios
    except Exception as e:
        print(f"An unexpected error occurred during ratio calculation: {e}")
        return {}

    return ratios

def calculate_profitability_ratios(income_statement_df, balance_sheet_df):
    """
    Calculates key profitability ratios from income statement and balance sheet DataFrames.
    Returns a dictionary of ratios.
    """
    if income_statement_df is None or balance_sheet_df is None:
        return {}

    profitability_ratios = {}
    try:
        # Ensure income_statement_df is properly indexed and has 'Amount' column
        # It comes as a Series in the projection loop, so convert to DataFrame for consistency with .loc['Category', 'Amount']
        if isinstance(income_statement_df, pd.Series):
             income_statement_df = income_statement_df.to_frame(name='Amount')
        
        revenue = income_statement_df.loc['Revenue', 'Amount']
        gross_profit = income_statement_df.loc['Gross Profit', 'Amount']
        net_income = income_statement_df.loc['Net Income', 'Amount']
        total_assets = balance_sheet_df.loc['TOTAL ASSETS', 'Amount']
        total_equity = balance_sheet_df.loc['TOTAL EQUITY', 'Amount']

        if revenue != 0: # Check for non-zero revenue
            profitability_ratios['Gross Profit Margin (%)'] = (gross_profit / revenue) * 100
            profitability_ratios['Net Profit Margin (%)'] = (net_income / revenue) * 100
        else:
            profitability_ratios['Gross Profit Margin (%)'] = 0.0
            profitability_ratios['Net Profit Margin (%)'] = 0.0

        if total_assets != 0: # Check for non-zero assets
            profitability_ratios['Return on Assets (ROA) (%)'] = (net_income / total_assets) * 100
        else:
            profitability_ratios['Return on Assets (ROA) (%)'] = float('inf') if net_income > 0 else 0.0 # Handle division by zero

        if total_equity != 0: # Check for non-zero equity
            profitability_ratios['Return on Equity (ROE) (%)'] = (net_income / total_equity) * 100
        else:
            profitability_ratios['Return on Equity (ROE) (%)'] = float('inf') if net_income > 0 else 0.0 # Handle division by zero


    except KeyError as e:
        print(f"Missing key in financial statements for profitability ratio calculation: {e}")
        return {}
    except ZeroDivisionError:
        print("Zero division occurred during profitability ratio calculation (e.g., zero revenue, assets, or equity).")
        # Handled within the if conditions for revenue, total_assets, total_equity
        return profitability_ratios # Return partially calculated ratios
    except Exception as e:
        print(f"An unexpected error occurred during profitability ratio calculation: {e}")
        return {}

    return profitability_ratios

def calculate_financial_health_score(ratios):
    """
    Calculates a financial health score based on key ratios.
    Score is out of 10 for each, then averaged for overall.
    """
    individual_scores = {}
    overall_score = 0
    num_ratios_scored = 0

    # Current Ratio (Ideal > 2.0, Good 1.5-2.0, OK 1.0-1.5, Bad < 1.0)
    cr = ratios.get('Current Ratio')
    if cr is not None and cr != float('inf'):
        if cr >= 2.5: individual_scores['Current Ratio Score'] = 10
        elif cr >= 2.0: individual_scores['Current Ratio Score'] = 8
        elif cr >= 1.5: individual_scores['Current Ratio Score'] = 6
        elif cr >= 1.0: individual_scores['Current Ratio Score'] = 4
        else: individual_scores['Current Ratio Score'] = 2
        overall_score += individual_scores['Current Ratio Score']
        num_ratios_scored += 1

    # Quick Ratio (Ideal > 1.0, Good 0.7-1.0, OK 0.5-0.7, Bad < 0.5)
    qr = ratios.get('Quick Ratio')
    if qr is not None and qr != float('inf'):
        if qr >= 1.5: individual_scores['Quick Ratio Score'] = 10
        elif qr >= 1.0: individual_scores['Quick Ratio Score'] = 8
        elif qr >= 0.7: individual_scores['Quick Ratio Score'] = 6
        elif qr >= 0.5: individual_scores['Quick Ratio Score'] = 4
        else: individual_scores['Quick Ratio Score'] = 2
        overall_score += individual_scores['Quick Ratio Score']
        num_ratios_scored += 1

    # Debt-to-Equity Ratio (Ideal < 1.0, Good 1.0-2.0, OK 2.0-3.0, Bad > 3.0)
    der = ratios.get('Debt-to-Equity Ratio')
    if der is not None and der != float('inf'):
        if der <= 0.5: individual_scores['Debt-to-Equity Ratio Score'] = 10
        elif der <= 1.0: individual_scores['Debt-to-Equity Ratio Score'] = 8
        elif der <= 2.0: individual_scores['Debt-to-Equity Ratio Score'] = 6
        elif der <= 3.0: individual_scores['Debt-to-Equity Ratio Score'] = 4
        else: individual_scores['Debt-to-Equity Ratio Score'] = 2
        overall_score += individual_scores['Debt-to-Equity Ratio Score']
        num_ratios_scored += 1

    # Debt-to-Assets Ratio (Ideal < 0.5, Good 0.5-0.7, OK 0.7-0.9, Bad > 0.9)
    dar = ratios.get('Debt-to-Assets Ratio')
    if dar is not None and dar != float('inf'):
        if dar <= 0.4: individual_scores['Debt-to-Assets Ratio Score'] = 10
        elif dar <= 0.6: individual_scores['Debt-to-Assets Ratio Score'] = 8
        elif dar <= 0.8: individual_scores['Debt-to-Assets Ratio Score'] = 6
        elif dar <= 0.9: individual_scores['Debt-to-Assets Ratio Score'] = 4
        else: individual_scores['Debt-to-Assets Ratio Score'] = 2
        overall_score += individual_scores['Debt-to-Assets Ratio Score']
        num_ratios_scored += 1
    
    # Net Profit Margin (%) (Higher is better, context-dependent)
    npm = ratios.get('Net Profit Margin (%)')
    if npm is not None: # Can be negative
        if npm >= 20.0: individual_scores['Net Profit Margin Score'] = 10
        elif npm >= 10.0: individual_scores['Net Profit Margin Score'] = 8
        elif npm >= 5.0: individual_scores['Net Profit Margin Score'] = 6
        elif npm >= 1.0: individual_scores['Net Profit Margin Score'] = 4
        else: individual_scores['Net Profit Margin Score'] = 2 # Even if negative
        overall_score += individual_scores['Net Profit Margin Score']
        num_ratios_scored += 1

    # Return on Assets (ROA) (%) (Higher is better)
    roa = ratios.get('Return on Assets (ROA) (%)')
    if roa is not None and roa != float('inf'):
        if roa >= 15.0: individual_scores['ROA Score'] = 10
        elif roa >= 10.0: individual_scores['ROA Score'] = 8
        elif roa >= 5.0: individual_scores['ROA Score'] = 6
        elif roa >= 1.0: individual_scores['ROA Score'] = 4
        else: individual_scores['ROA Score'] = 2
        overall_score += individual_scores['ROA Score']
        num_ratios_scored += 1

    # Return on Equity (ROE) (%) (Higher is better)
    roe = ratios.get('Return on Equity (ROE) (%)')
    if roe is not None and roe != float('inf'):
        if roe >= 25.0: individual_scores['ROE Score'] = 10
        elif roe >= 15.0: individual_scores['ROE Score'] = 8
        elif roe >= 8.0: individual_scores['ROE Score'] = 6
        elif roe >= 2.0: individual_scores['ROE Score'] = 4
        else: individual_scores['ROE Score'] = 2
        overall_score += individual_scores['ROE Score']
        num_ratios_scored += 1

    overall_percentage = (overall_score / (num_ratios_scored * 10)) * 100 if num_ratios_scored > 0 else 0

    return {
        'individual_scores': individual_scores,
        'overall_score': overall_score,
        'overall_percentage': overall_percentage
    }


# --- NEW FUNCTIONS FOR MULTI-PERIOD PROJECTION ---

def project_income_statement(current_revenue, current_cogs, current_operating_expenses, current_interest_expense, tax_rate_pct,
                             num_periods, revenue_growth_rate_pct, cogs_as_pct_revenue, opex_as_pct_revenue,
                             interest_as_pct_of_prev_long_term_debt, depreciation_rate_pct, current_ppe, current_long_term_debt,
                             asset_growth_rate_pct, liability_growth_rate_pct):

    projected_is_data = {}
    projected_net_incomes = [0.0] * (num_periods + 1)
    projected_depreciations = [0.0] * (num_periods + 1)
    
    initial_is_df = generate_income_statement(current_revenue, current_cogs, current_operating_expenses, current_interest_expense, tax_rate_pct)
    
    if initial_is_df is None:
        return pd.DataFrame(), [], []

    projected_is_data['Year 0'] = initial_is_df['Amount'].copy()
    initial_depreciation = current_ppe * (depreciation_rate_pct / 100)
    
    if 'Depreciation' not in projected_is_data['Year 0'].index:
        projected_is_data['Year 0']['Depreciation'] = 0.0
    projected_is_data['Year 0'].loc['Depreciation'] = initial_depreciation
    
    projected_net_incomes[0] = initial_is_df.loc['Net Income', 'Amount']
    projected_depreciations[0] = initial_depreciation

    current_rev = current_revenue
    current_ppe_for_depreciation_calc = current_ppe
    prev_period_long_term_debt_for_is_calc = current_long_term_debt

    for i in range(1, num_periods + 1):
        projected_revenue = current_rev * (1 + revenue_growth_rate_pct / 100)
        projected_cogs = projected_revenue * (cogs_as_pct_revenue / 100)
        projected_gross_profit = projected_revenue - projected_cogs
        projected_operating_expenses = projected_revenue * (opex_as_pct_revenue / 100)
        
        # Update PPE for depreciation based on asset growth rate
        current_ppe_for_depreciation_calc *= (1 + asset_growth_rate_pct / 100)
        projected_depreciation = current_ppe_for_depreciation_calc * (depreciation_rate_pct / 100)
        
        # Update Long-term Debt for interest based on liability growth rate
        prev_period_long_term_debt_for_is_calc *= (1 + liability_growth_rate_pct / 100)
        projected_interest_expense = prev_period_long_term_debt_for_is_calc * (interest_as_pct_of_prev_long_term_debt / 100)
        
        projected_ebit = projected_gross_profit - projected_operating_expenses
        projected_earnings_before_tax = projected_ebit - projected_interest_expense
        projected_taxes = projected_earnings_before_tax * (tax_rate_pct / 100) if projected_earnings_before_tax > 0 else 0
        projected_net_income = projected_earnings_before_tax - projected_taxes

        current_period_is_series = pd.Series({
            'Revenue': projected_revenue,
            'Cost of Goods Sold': projected_cogs,
            'Gross Profit': projected_gross_profit,
            'Operating Expenses': projected_operating_expenses,
            'EBIT (Earnings Before Interest & Taxes)': projected_ebit,
            'Interest Expense': projected_interest_expense,
            'Earnings Before Tax': projected_earnings_before_tax,
            f'Taxes ({tax_rate_pct:.1f}%)': projected_taxes,
            'Net Income': projected_net_income,
            'Depreciation': projected_depreciation
        })
        projected_is_data[f'Year {i}'] = current_period_is_series
        
        projected_net_incomes[i] = projected_net_income
        projected_depreciations[i] = projected_depreciation
        
        current_rev = projected_revenue

    projected_is_df = pd.DataFrame(projected_is_data)
    projected_is_df.rename(index={f'Taxes ({tax_rate_pct:.1f}%)': 'Taxes'}, inplace=True)
    return projected_is_df, projected_net_incomes, projected_depreciations


def project_balance_sheet(current_cash, current_ar, current_inv, current_ppe_curr,
                          current_prop_plant_equip, current_lti,
                          current_ap, current_stl, current_dr,
                          current_ltd, current_cs, current_re,
                          num_periods, asset_growth_rate_pct, liability_growth_rate_pct,
                          equity_growth_rate_pct, projected_net_incomes, depreciation_rate_pct,
                          dividend_payout_ratio_pct): # <--- NEW ARGUMENT

    projected_raw_values_by_year = {f'Year {i}': {} for i in range(num_periods + 1)}
    
    initial_values = {
        'Cash': current_cash, 'Accounts Receivable': current_ar, 'Inventory': current_inv,
        'Prepaid Expenses': current_ppe_curr, 'Property, Plant & Equipment': current_prop_plant_equip,
        'Long-term Investments': current_lti, 'Accounts Payable': current_ap,
        'Short-term Loans': current_stl, 'Deferred Revenue': current_dr,
        'Long-term Debt': current_ltd, 'Common Stock': current_cs,
        'Retained Earnings': current_re
    }
    
    projected_raw_values_by_year['Year 0'] = initial_values.copy()
    projected_long_term_debts = [current_ltd] * (num_periods + 1) # Initialize all with current LTD
    projected_dividends_paid = [0.0] * (num_periods + 1) # To store calculated dividends

    current_period_values = initial_values.copy()

    for i in range(1, num_periods + 1):
        # NOTE: Cash is calculated as a plug at the end of the loop iteration.
        new_ar = current_period_values['Accounts Receivable'] * (1 + asset_growth_rate_pct / 100)
        new_inv = current_period_values['Inventory'] * (1 + asset_growth_rate_pct / 100)
        new_ppe_curr = current_period_values['Prepaid Expenses'] * (1 + asset_growth_rate_pct / 100)
        
        new_prop_plant_equip = current_period_values['Property, Plant & Equipment'] * (1 + asset_growth_rate_pct / 100)
        new_lti = current_period_values['Long-term Investments'] * (1 + asset_growth_rate_pct / 100)

        new_ap = current_period_values['Accounts Payable'] * (1 + liability_growth_rate_pct / 100)
        new_stl = current_period_values['Short-term Loans'] * (1 + liability_growth_rate_pct / 100)
        new_dr = current_period_values['Deferred Revenue'] * (1 + liability_growth_rate_pct / 100)
        new_ltd = current_period_values['Long-term Debt'] * (1 + liability_growth_rate_pct / 100)
        projected_long_term_debts[i] = new_ltd # Store for CFS linking

        new_cs = current_period_values['Common Stock'] * (1 + equity_growth_rate_pct / 100)
        
        # Calculate Dividends Paid based on Net Income and Payout Ratio
        current_net_income = projected_net_incomes[i]
        dividends_for_this_year = current_net_income * (dividend_payout_ratio_pct / 100)
        if dividends_for_this_year < 0: # Cannot pay negative dividends
            dividends_for_this_year = 0
        projected_dividends_paid[i] = dividends_for_this_year # Store for CFS

        # Retained Earnings = Previous RE + Current Period Net Income - Dividends Paid
        new_re = current_period_values['Retained Earnings'] + current_net_income - dividends_for_this_year

        total_assets_before_cash = (
            new_ar + new_inv + new_ppe_curr +
            new_prop_plant_equip + new_lti
        )

        total_liabilities_equity = (
            new_ap + new_stl + new_dr + new_ltd +
            new_cs + new_re
        )

        # Calculate Cash as the plug
        new_cash = total_liabilities_equity - total_assets_before_cash
        
        projected_values_for_year_i = {
            'Cash': new_cash,
            'Accounts Receivable': new_ar,
            'Inventory': new_inv,
            'Prepaid Expenses': new_ppe_curr,
            'Property, Plant & Equipment': new_prop_plant_equip,
            'Long-term Investments': new_lti,
            'Accounts Payable': new_ap,
            'Short-term Loans': new_stl,
            'Deferred Revenue': new_dr,
            'Long-term Debt': new_ltd,
            'Common Stock': new_cs,
            'Retained Earnings': new_re
        }
        
        projected_raw_values_by_year[f'Year {i}'] = projected_values_for_year_i
        current_period_values = projected_values_for_year_i # Update for next iteration

    full_projected_bs_dfs = {}
    for i in range(num_periods + 1):
        year_col = f'Year {i}'
        values = projected_raw_values_by_year[year_col]

        bs_df_for_year = generate_balance_sheet(
            values['Cash'], values['Accounts Receivable'], values['Inventory'], values['Prepaid Expenses'],
            values['Property, Plant & Equipment'], values['Long-term Investments'],
            values['Accounts Payable'], values['Short-term Loans'], values['Deferred Revenue'],
            values['Long-term Debt'], values['Common Stock'], values['Retained Earnings']
        )
        
        if bs_df_for_year is None:
            print(f"DEBUG: FINAL CHECK - Balance Sheet imbalance detected by generate_balance_sheet in {year_col} AFTER PLUGGING CASH. This should be minimal.")
            total_assets_final_check = sum(values[k] for k in ['Cash', 'Accounts Receivable', 'Inventory', 'Prepaid Expenses', 'Property, Plant & Equipment', 'Long-term Investments'])
            total_liabilities_equity_final_check = sum(values[k] for k in ['Accounts Payable', 'Short-term Loans', 'Deferred Revenue', 'Long-term Debt', 'Common Stock', 'Retained Earnings'])
            print(f"DEBUG: Assets for {year_col}: {total_assets_final_check:,.2f}")
            print(f"DEBUG: Liabilities & Equity for {year_col}: {total_liabilities_equity_final_check:,.2f}")
            print(f"DEBUG: Difference for {year_col}: {total_assets_final_check - total_liabilities_equity_final_check:,.2f}")
            return None, None, None # Return None if there's still an issue

        full_projected_bs_dfs[year_col] = bs_df_for_year

    return full_projected_bs_dfs, projected_long_term_debts, projected_dividends_paid # <--- NEW RETURN VALUE


def generate_cash_flow_statement(prev_bs_df, current_bs_df, current_is_series, current_depreciation_value, current_dividends_paid_value): # <--- NEW ARGUMENT
    """
    Generates a Cash Flow Statement (Indirect Method) for a single period
    given the previous period's BS, current period's BS, and current IS.
    """
    if prev_bs_df is None or current_bs_df is None or current_is_series is None:
        return None

    try:
        if isinstance(current_is_series, pd.DataFrame):
            net_income = current_is_series.loc['Net Income', 'Amount']
        else: # Assume it's a Series
            net_income = current_is_series.loc['Net Income']

        print(f"DEBUG CFS: Net Income: {net_income}")
        print(f"DEBUG CFS: Current Depreciation Value: {current_depreciation_value}")
        print(f"DEBUG CFS: Current Dividends Paid Value: {current_dividends_paid_value}") # DEBUG PRINT

        # Operating Activities
        cfo_start = net_income + current_depreciation_value

        delta_ar = current_bs_df.loc['Accounts Receivable', 'Amount'] - prev_bs_df.loc['Accounts Receivable', 'Amount']
        delta_inv = current_bs_df.loc['Inventory', 'Amount'] - prev_bs_df.loc['Inventory', 'Amount']
        delta_ppe_curr = current_bs_df.loc['Prepaid Expenses', 'Amount'] - prev_bs_df.loc['Prepaid Expenses', 'Amount']

        print(f"DEBUG CFS: delta_ar: {delta_ar}, delta_inv: {delta_inv}, delta_ppe_curr: {delta_ppe_curr}")

        cfo_adj_assets = -delta_ar - delta_inv - delta_ppe_curr

        delta_ap = current_bs_df.loc['Accounts Payable', 'Amount'] - prev_bs_df.loc['Accounts Payable', 'Amount']
        delta_dr = current_bs_df.loc['Deferred Revenue', 'Amount'] - prev_bs_df.loc['Deferred Revenue', 'Amount']
        
        print(f"DEBUG CFS: delta_ap: {delta_ap}, delta_dr: {delta_dr}")

        cfo_adj_liabilities = delta_ap + delta_dr

        cash_from_operating_activities = cfo_start + cfo_adj_assets + cfo_adj_liabilities

        # Investing Activities
        delta_ppe = current_bs_df.loc['Property, Plant & Equipment', 'Amount'] - prev_bs_df.loc['Property, Plant & Equipment', 'Amount']
        capital_expenditure = delta_ppe + current_depreciation_value # This is the implied CAPEX (cash outflow for new assets)
        
        delta_lti = current_bs_df.loc['Long-term Investments', 'Amount'] - prev_bs_df.loc['Long-term Investments', 'Amount']
        
        print(f"DEBUG CFS: delta_ppe: {delta_ppe}, capital_expenditure: {capital_expenditure}, delta_lti: {delta_lti}")

        cash_from_investing_activities = -capital_expenditure - delta_lti

        # Financing Activities
        delta_stl = current_bs_df.loc['Short-term Loans', 'Amount'] - prev_bs_df.loc['Short-term Loans', 'Amount']
        delta_ltd = current_bs_df.loc['Long-term Debt', 'Amount'] - prev_bs_df.loc['Long-term Debt', 'Amount']
        delta_cs = current_bs_df.loc['Common Stock', 'Amount'] - prev_bs_df.loc['Common Stock', 'Amount']
        
        # Use the provided current_dividends_paid_value directly
        # The previous calculation based on RE change is now replaced by the direct input from BS projection
        dividends_paid_for_cfs = current_dividends_paid_value 

        print(f"DEBUG CFS: delta_stl: {delta_stl}, delta_ltd: {delta_ltd}, delta_cs: {delta_cs}, dividends_paid: {dividends_paid_for_cfs}")

        cash_from_financing_activities = delta_stl + delta_ltd + delta_cs - dividends_paid_for_cfs

        # Net Change in Cash
        net_change_in_cash = cash_from_operating_activities + cash_from_investing_activities + cash_from_financing_activities

        beginning_cash = prev_bs_df.loc['Cash', 'Amount']
        ending_cash_actual_from_bs = current_bs_df.loc['Cash', 'Amount']

        print(f"DEBUG CFS: net_change_in_cash: {net_change_in_cash}, beginning_cash: {beginning_cash}, ending_cash_actual_from_bs: {ending_cash_actual_from_bs}")

        categories_list = [
            'Cash Flow from Operating Activities:',
            '    Net Income',
            '    Depreciation',
            '    Decrease/(Increase) in Accounts Receivable',
            '    Decrease/(Increase) in Inventory',
            '    Decrease/(Increase) in Prepaid Expenses',
            '    Increase/(Decrease) in Accounts Payable',
            '    Increase/(Decrease) in Deferred Revenue',
            'Cash Flow from Investing Activities:',
            '    Capital Expenditures (Purchase of PPE)',
            '    Purchase/Sale of Long-term Investments',
            'Cash Flow from Financing Activities:',
            '    Proceeds from Short-term Loans',
            '    Proceeds from Long-term Debt',
            '    Proceeds from Issuance of Common Stock',
            '    Dividends Paid',
            'Net Change in Cash',
            'Beginning Cash Balance',
            'Ending Cash Balance (Target from BS)'
        ]
        
        amounts_list = [
            cash_from_operating_activities,
            net_income,
            current_depreciation_value,
            -delta_ar,
            -delta_inv,
            -delta_ppe_curr,
            delta_ap,
            delta_dr,
            cash_from_investing_activities,
            -capital_expenditure,
            -delta_lti,
            cash_from_financing_activities,
            delta_stl,
            delta_ltd,
            delta_cs,
            -dividends_paid_for_cfs, # Use the direct dividends value
            net_change_in_cash,
            beginning_cash,
            ending_cash_actual_from_bs
        ]

        print(f"DEBUG CFS: Length of Categories List: {len(categories_list)}")
        print(f"DEBUG CFS: Length of Amounts List: {len(amounts_list)}")

        data = {
            'Category': categories_list,
            'Amount': amounts_list
        }
        df = pd.DataFrame(data)
        df.set_index('Category', inplace=True)
        return df

    except KeyError as e:
        print(f"DEBUG CFS Error: Missing key in financial statements for Cash Flow calculation: {e}")
        traceback.print_exc()
        return None
    except Exception as e:
        print(f"DEBUG CFS Error: An unexpected error occurred during Cash Flow calculation: {e}")
        traceback.print_exc()
        return None


def generate_growth_recommendations(current_health_score_data, final_projected_health_score_data,
                                    current_net_income, final_projected_net_income, num_periods):
    """
    Generates actionable recommendations for company growth based on current and projected financial health.
    """
    recommendations = []

    current_overall_score = current_health_score_data.get('overall_percentage', 0)
    final_overall_score = final_projected_health_score_data.get('overall_percentage', 0)

    recommendations.append(f"### Growth & Health Recommendations for the next {num_periods} years:")

    if final_overall_score >= 80:
        recommendations.append("📈 **Excellent Projected Financial Health!** Your current projections indicate a very strong financial position. Continue monitoring key drivers.")
    elif final_overall_score >= 60:
        recommendations.append("👍 **Good Projected Financial Health.** The company is projected to be in a healthy state. Focus on optimizing specific areas for even better performance.")
    elif final_overall_score >= 40:
        recommendations.append("⚠️ **Moderate Projected Financial Health.** There are areas for improvement. Targeted strategies can significantly enhance future growth and stability.")
    else:
        recommendations.append("🚨 **Challenging Projected Financial Health.** Immediate attention to key financial drivers is recommended to improve the company's outlook.")

    recommendations.append("#### Specific Areas for Improvement (Based on Projected Performance):")

    # Analyze individual ratio scores from the FINAL projected period
    final_individual_scores = final_projected_health_score_data.get('individual_scores', {})

    # Liquidity
    if final_individual_scores.get('Current Ratio Score', 10) < 6 or final_individual_scores.get('Quick Ratio Score', 10) < 6:
        recommendations.append("- **Liquidity:** Your projected liquidity ratios are low. Consider optimizing current asset management (e.g., faster collection of receivables, efficient inventory) or reducing short-term liabilities. Adjusting `Asset Growth Rate` relative to `Liability Growth Rate` in the sidebar could help, or consider reducing `Dividend Payout Ratio` to retain more cash.")

    # Solvency
    if final_individual_scores.get('Debt-to-Equity Ratio Score', 10) < 6:
        recommendations.append("- **Solvency (Debt):** High projected debt levels relative to equity. Evaluate strategies to reduce `Liability Growth Rate` or increase `Common Stock Growth Rate` to strengthen your equity base and reduce financial risk.")

    # Profitability
    if final_individual_scores.get('Net Profit Margin Score', 10) < 6:
        recommendations.append("- **Profitability (Margins):** Your projected net profit margin is low. Focus on improving operational efficiency by evaluating opportunities to reduce `COGS as % of Revenue` or `Operating Expenses as % of Revenue`. Increasing `Revenue Growth Rate` will also significantly boost net income.")

    # Efficiency (ROA/ROE)
    if final_individual_scores.get('ROA Score', 10) < 6 or final_individual_scores.get('ROE Score', 10) < 6:
        recommendations.append("- **Efficiency (Asset/Equity Utilization):** Projected Return on Assets (ROA) or Return on Equity (ROE) is low. This suggests assets/equity are not being utilized efficiently to generate profit. Focus on improving `Net Profit Margin` and ensuring that `Asset Growth Rate` is aligned with revenue growth to avoid idle assets.")

    # General Growth Outlook
    if final_projected_net_income <= current_net_income * 1.05 and num_periods > 1: # If net income growth is stagnant or negative over multiple periods
        recommendations.append("- **Overall Growth:** Your projected net income growth is stagnant or declining. Re-evaluate your `Revenue Growth Rate` assumption. Aggressive but realistic revenue growth is key for long-term expansion.")
    elif final_projected_net_income < 0:
        recommendations.append("- **Profitability Concern:** Your company is projected to be unprofitable in the final year. This requires immediate attention. Focus on significantly increasing `Revenue Growth Rate` and aggressively reducing `COGS as % of Revenue` and `Operating Expenses as % of Revenue`.")


    recommendations.append("\n*Adjust the corresponding input sliders in the sidebar to test the impact of these changes on your projections.*")

    return recommendations