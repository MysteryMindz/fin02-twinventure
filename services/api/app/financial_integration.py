"""Opt-in unified cost/operations results; legacy finance and proof stay unchanged.

Inventory purchases are cash outlays, not an additional operating expense. Monthly
COGS is accrued on sales, with explicit simplification for stock price changes.
"""
from pydantic import BaseModel, Field, model_validator, ConfigDict
from .working_capital import WorkingCapitalPlan, project_working_capital
from .operations_simulation import OperationsSimulation, simulate_operations
from .engine import month_parameters


class StartupCostAllocation(BaseModel):
    model_config = ConfigDict(extra='forbid')
    equipment: float = Field(default=0, ge=0, le=1e11)
    deposits: float = Field(default=0, ge=0, le=1e11)


class IntegratedFinanceRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    plan: WorkingCapitalPlan = Field(default_factory=WorkingCapitalPlan)
    startup: StartupCostAllocation = Field(default_factory=StartupCostAllocation)
    seed: int = Field(default=42, ge=0, le=2**32-1)
    runs: int = Field(default=1000, ge=100, le=20000)

    @model_validator(mode="after")
    def validate_accounting_and_workload(self):
        included_inventory = (self.plan.initial_inventory_units*self.plan.case.variable_cost
                              if self.plan.inventory_already_in_setup_cost else 0)
        if self.startup.equipment + self.startup.deposits + included_inventory > self.plan.case.setup_cost + 1e-8:
            raise ValueError('Equipment, deposits and prepaid opening inventory cannot exceed total setup cost')
        if self.runs * self.plan.case.months > 400_000:
            raise ValueError('Integrated simulation exceeds 400,000 path-months')
        return self


def project_integrated_finance(req: IntegratedFinanceRequest) -> dict:
    p = req.plan
    c = p.case
    deterministic = project_working_capital(p)
    stochastic = simulate_operations(OperationsSimulation.model_validate({
        **p.model_dump(mode='json'), 'seed': req.seed, 'runs': req.runs
    }))
    row = deterministic['monthly'][0]
    first_marketing = month_parameters(c, p.shock, 1)[0]
    capital = c.capital
    initial_purchase = deterministic['initial_inventory_cash']
    prepaid_inventory = p.initial_inventory_units*c.variable_cost if p.inventory_already_in_setup_cost else 0
    after_setup = capital - c.setup_cost
    cost_breakdown = {
        'starting_capital': round(capital, 2),
        'setup_and_equipment_spending': round(c.setup_cost, 2),
        'equipment_spending': round(req.startup.equipment, 2),
        'deposits_and_setup': round(req.startup.deposits, 2),
        'other_setup_spending': round(c.setup_cost - req.startup.equipment - req.startup.deposits - prepaid_inventory, 2),
        'opening_inventory_included_in_setup_value': round(prepaid_inventory,2),
        'opening_inventory_units': p.initial_inventory_units,
        'opening_inventory_spending': initial_purchase,
        'opening_inventory_included_in_setup': p.inventory_already_in_setup_cost,
        'cash_after_setup': round(after_setup, 2),
        'cash_after_startup_and_inventory': round(after_setup - initial_purchase + p.loan_drawdown, 2),
        'monthly_fixed_expenses': round(c.fixed_cost, 2),
        'month_one_marketing': round(first_marketing, 2),
        'month_one_procurement_cost_of_goods': row['cogs_booked'],
        'month_one_inventory_cash_purchases': row['inventory_purchases_paid'],
        'month_one_operating_profit': row['operating_profit'],
        'month_one_cash_change': row['cash_change'],
    }
    return {'model_version': 'financial-operations-1.0.0',
            'cost_breakdown': cost_breakdown,
            'deterministic': deterministic, 'stochastic': stochastic,
            'constraints': {'monthly_stock_limit': c.stock_limit_per_month,
                            'monthly_equipment_capacity': c.capacity_per_day*c.operating_days,
                            'monthly_staff_capacity': c.staff_capacity_per_day*c.operating_days},
            'scope': 'Opt-in integrated financial and operational results; forecast/proof v1 unchanged',
            'limitations': ['Revenue and COGS are accrual; purchases, customer collections and debt affect cash.',
                            'Historical stock cost layers and taxes are not modeled.',
                            'Simulated risk is conditional on assumed demand/cost distributions, not calibrated.']}
