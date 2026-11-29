"""Restricted local decision assistant: typed tool calls, never arbitrary LLM-generated finances.

Use rules as an always-available fallback, with a transparent list of actual tools called.
This does NOT claim natural-language LLM reasoning without a configured model.
"""
from __future__ import annotations
import re
from pydantic import BaseModel, Field
from .models import BusinessCase, Shock
from .engine import monthly_forecast
from .insights import risks, pricing, scenarios
from .decisions import priorities, reverse
from .validation import missions as validation_missions

class CopilotQuestion(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    shock: Shock = Field(default_factory=Shock)
    question: str = Field(min_length=5, max_length=500)


def ask(q:CopilotQuestion)->dict:
    question=q.question.casefold()
    forecast=monthly_forecast(q.case,q.shock)
    summary=forecast['summary']
    tools=['monthly_forecast']
    lines=[]
    evidence=[]
    if any(k in question for k in ('validation mission', 'validate next', 'test next', 'what to validate', 'which mission')):
        planned = validation_missions(q.case)
        tools.append('validation_missions')
        lines.append('Proposed validation missions (not executed; no externally authenticated evidence):')
        for item in planned['missions'][:3]:
            lines.append(f"{item['critical_assumption']}: {item['experiment']}; budget INR {item['proposed_budget']:,.0f}. {item['decision_threshold']}")
        evidence = ['model_forecast', 'proposed_heuristic_experiments']
    elif 'shock' in question and any(k in question for k in ('change', 'profit', 'impact', 'demand', 'supplier')):
        before = monthly_forecast(q.case)['monthly'][0]['operating_profit']
        after = forecast['monthly'][0]['operating_profit']
        tools.append('baseline_vs_shock')
        lines.append(f"Month-one operating profit: baseline INR {before:,.0f}; selected shock INR {after:,.0f}; modeled change INR {after-before:,.0f}.")
        lines.append('The change follows the specified modeled shock and assumed demand/cost response, not an observed causal effect.')
        evidence = ['model_forecast', 'specified_shock']
    elif any(k in question for k in ('risk','fail','shortfall','bankrupt','runway','lose money')):
        r=risks(q.case,q.shock)
        tools.append('risks')
        lines.append(f"Model-conditional minimum cash: INR {summary['minimum_cash']:,.0f}; first shortfall month: {summary['first_cash_shortfall_month'] or 'none in horizon'}.")
        lines.extend(f"{risk['label']}: {risk['trigger']}" for risk in r['risks'][:4])
        evidence=['model_forecast','risk_rules']
    elif any(k in question for k in ('price','pricing','charge','discount')):
        p=pricing(q.case);tools.append('pricing')
        best=p['best_under_assumptions']
        lines.append(f"The tested price with highest month-one modeled operating profit is INR {best['price']:,.2f}, with profit INR {best['operating_profit_month_1']:,.0f}.")
        lines.append('This is not evidence of actual customer willingness to pay. Test a real pricing experiment before committing.')
        evidence=['model_forecast','assumed_elasticity']
    elif any(k in question for k in ('customer','demand','break even','break-even','orders','sales target')):
        tools.append('reverse')
        solved=reverse(q.case,q.shock,0,q.case.months)
        lines.append(f"Monthly break-even modeled orders: {summary['break_even_monthly_orders']}; operational capacity: {summary['maximum_monthly_capacity']:.0f}.")
        lines.append(f"To have nonnegative closing cash by month {q.case.months}, minimum assumed daily demand is {solved.get('minimum_modeled_daily_demand','not feasible within capacity')}.")
        evidence=['model_forecast','reverse_model']
    elif any(k in question for k in ('evidence','validate','research','experiment','uncertain')):
        priority=priorities(q.case);tools.append('priorities')
        lines.append('Highest-priority assumptions to investigate based on conditional cash sensitivity:')
        lines.extend(f"{p['label']}: {p['experiment']}" for p in priority['priorities'][:3])
        evidence=['sensitivity_heuristic']
    elif any(k in question for k in ('competitor', 'local market', 'market research', 'market share')):
        lines.append('No external market research was performed. Competitor names, market share and rival revenue cannot be independently verified by this offline assistant.')
        lines.append('Use a documented competitor source or the separately attributed market context tool; listings do not establish revenue or market share.')
        evidence = ['source_unavailable']
    elif any(k in question for k in ('scenario','worst','best','compare','upside')):
        result=scenarios(q.case);tools.append('scenarios')
        for s in result['scenarios']:
            lines.append(f"{s['label']}: closing cash INR {s['summary']['closing_cash']:,.0f}.")
        evidence=['scenario_rules']
    else:
        lines.append(f"Under your inputs, month-one operating profit is INR {forecast['monthly'][0]['operating_profit']:,.0f} and horizon closing cash is INR {summary['closing_cash']:,.0f}.")
        lines.append('Ask specifically about risk, pricing, demand, validation, or scenarios for a model-backed explanation.')
        evidence=['model_forecast']
    return {"answer":"\n".join(lines),"tools_called":tools,"evidence_basis":evidence,
            "mode":"offline_restricted_tool_router", "limitations":"Question classification is keyword-based; not an independently verified market source; no live LLM, no investment advice."}
