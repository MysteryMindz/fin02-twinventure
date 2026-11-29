"""Deterministic inventory, receivables, payables and financing sidecar.

This is an *explicitly separate* accrual-vs-cash planning model. The base Monte Carlo
engine does not yet incorporate its dynamics; do not claim integrated probabilistic
working-capital risk. All inputs remain hypothetical without founder evidence.
"""
from __future__ import annotations

from pydantic import BaseModel, Field, model_validator
from .engine import demand_factor, month_parameters
from .models import BusinessCase, Shock, MODEL_VERSION


class WorkingCapitalPlan(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    shock: Shock = Field(default_factory=Shock)
    initial_inventory_units: float = Field(default=2500, ge=0, le=1e8)
    reorder_quantity_units: float = Field(default=2000, ge=0, le=1e8)
    reorder_point_units: float = Field(default=1500, ge=0, le=1e8)
    maximum_storage_units: float = Field(default=7000, ge=0, le=1e8)
    supplier_lead_months: int = Field(default=0, ge=0, le=12)
    supplier_credit_months: int = Field(default=0, ge=0, le=12)
    customer_collection_delay_months: int = Field(default=0, ge=0, le=12)
    inventory_already_in_setup_cost: bool = False
    loan_drawdown: float = Field(default=0, ge=0, le=1e10)
    monthly_loan_interest_rate: float = Field(default=0, ge=0, le=0.25)
    monthly_principal_payment: float = Field(default=0, ge=0, le=1e10)

    @model_validator(mode="after")
    def check_inventory(self):
        if self.initial_inventory_units > self.maximum_storage_units:
            raise ValueError("Initial stock exceeds storage capacity")
        if self.reorder_quantity_units > self.maximum_storage_units:
            raise ValueError("Order quantity exceeds storage capacity")
        return self


def project_working_capital(p: WorkingCapitalPlan) -> dict:
    c, shock = p.case, p.shock
    inventory = float(p.initial_inventory_units)
    initial_stock_cash = 0 if p.inventory_already_in_setup_cost else inventory*c.variable_cost
    cash = c.capital-c.setup_cost-initial_stock_cash+p.loan_drawdown
    outstanding_debt=p.loan_drawdown
    # Queues indexed by calendar month, including the horizon+credit/lead tail.
    arrivals:dict[int,float]={}
    sales_receipts:dict[int,float]={}
    purchase_payments:dict[int,float]={}
    rows=[]
    minimum_cash=cash
    first_shortfall=0 if cash < 0 else None
    for month in range(1,c.months+1):
        beginning_cash=cash
        inventory=min(p.maximum_storage_units,inventory+arrivals.pop(month,0))
        marketing, demand_shock, unit_cost,_=month_parameters(c,shock,month)
        daily_demand=c.daily_orders*demand_factor(c,c.price,marketing)*c.competitor_multiplier*demand_shock*(1+c.monthly_growth)**(month-1)
        demanded=max(0,daily_demand*c.operating_days)
        staff_equipment_cap=min(c.capacity_per_day,c.staff_capacity_per_day)*c.operating_days
        fulfilled=min(demanded,staff_equipment_cap,inventory,c.stock_limit_per_month)
        inventory-=fulfilled
        revenue=fulfilled*c.price
        cost_of_goods=fulfilled*unit_cost
        profit=revenue-cost_of_goods-c.fixed_cost-marketing
        # Month 0 receipts are not needed: all sales begin in month 1.
        receipt_at=month+p.customer_collection_delay_months
        sales_receipts[receipt_at]=sales_receipts.get(receipt_at,0)+revenue
        # Inventory ordered at END of month, arriving at start of month+1+lead.
        ordered=0.0
        if inventory < p.reorder_point_units and p.reorder_quantity_units:
            in_transit=sum(quantity for due,quantity in arrivals.items() if due>month)
            space=max(0,p.maximum_storage_units-inventory-in_transit)
            ordered=min(p.reorder_quantity_units,space)
            if ordered>0:
                due=month+1+p.supplier_lead_months
                arrivals[due]=arrivals.get(due,0)+ordered
                payable_at=month+p.supplier_credit_months
                purchase_payments[payable_at]=purchase_payments.get(payable_at,0)+ordered*unit_cost
        received_cash=sales_receipts.pop(month,0)
        purchases_paid=purchase_payments.pop(month,0)
        interest=outstanding_debt*p.monthly_loan_interest_rate
        debt_repayment=min(outstanding_debt,p.monthly_principal_payment)
        outstanding_debt-=debt_repayment
        cash+=received_cash-purchases_paid-c.fixed_cost-marketing-interest-debt_repayment
        minimum_cash=min(minimum_cash,cash)
        if first_shortfall is None and cash<0:first_shortfall=month
        rows.append({
            "month":month,"opening_cash":round(beginning_cash,2),"demand":round(demanded,3),
            "orders":round(fulfilled,3),"unmet_orders":round(demanded-fulfilled,3),
            "inventory_end":round(inventory,3),"inventory_ordered":round(ordered,3),
            "stock_arriving_next_month":round(arrivals.get(month+1,0),3),
            "revenue_booked":round(revenue,2),"customer_cash_collected":round(received_cash,2),
            "cogs_booked":round(cost_of_goods,2),"inventory_purchases_paid":round(purchases_paid,2),
            "operating_profit":round(profit,2),"interest_paid":round(interest,2),
            "principal_paid":round(debt_repayment,2),"closing_cash":round(cash,2),
            "cash_change":round(cash-beginning_cash,2),"debt_outstanding":round(outstanding_debt,2),
        })
    return {
        "model_version":MODEL_VERSION,
        "scope":"deterministic inventory and cash-timing sidecar (not integrated into Monte Carlo)",
        "starting_cash":round(c.capital-c.setup_cost-initial_stock_cash+p.loan_drawdown,2),
        "initial_inventory_cash":round(initial_stock_cash,2),
        "monthly":rows,
        "summary":{
            "closing_cash":round(cash,2),"minimum_cash":round(minimum_cash,2),
            "first_cash_shortfall_month":first_shortfall,
            "total_accrual_operating_profit":round(sum(r["operating_profit"] for r in rows),2),
            "uncollected_revenue":round(sum(sales_receipts.values()),2),
            "unpaid_inventory_purchases":round(sum(purchase_payments.values()),2),
            "undelivered_inventory_units":round(sum(arrivals.values()),3),
            "debt_outstanding":round(outstanding_debt,2),
            "total_lost_orders":round(sum(r['unmet_orders'] for r in rows),3),
        },
        "caveats":[
            "Inventory cost is frozen at purchase time for cash; booked COGS uses month-of-sale cost rather than lot accounting.",
            "Supplier order paid according to selected credit delay; unpaid balances beyond horizon are reported.",
            "Loan funding enters starting cash and repayment affects cash, not operating profit.",
            "Tax, depreciation, supplier defaults and financing fees are excluded.",
            "When initial inventory is already included in setup cost, set inventory_already_in_setup_cost to avoid double-counting.",
        ],
    }
