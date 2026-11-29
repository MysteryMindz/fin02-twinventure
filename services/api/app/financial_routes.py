"""Additive Core finance routes; legacy /forecast and /proofs remain untouched."""
from fastapi import APIRouter
from .financial_integration import IntegratedFinanceRequest, project_integrated_finance
from .financial_constraints import ConstraintSolveRequest, solve_financial_constraint
from .operational_decisions import TimedRescueRequest, rescue_timed_operations

financial_router = APIRouter()


@financial_router.post('/api/v1/finance/integrated')
def integrated(req: IntegratedFinanceRequest):
    return project_integrated_finance(req)


@financial_router.post('/api/v1/reverse/financial-constraints')
def financial_constraints(req: ConstraintSolveRequest):
    return solve_financial_constraint(req)


@financial_router.post('/api/v1/operations/rescue/timed')
def timed_rescue(req: TimedRescueRequest):
    return rescue_timed_operations(req)
