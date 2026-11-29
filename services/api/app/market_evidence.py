"""User-supplied, inspectable market evidence. No invented competitor names.

A public POI listing is *not* a sales, footfall, or market-share estimate.
Data is supplied explicitly by the founder or an authorized data adapter.
"""
from __future__ import annotations

from datetime import date
from hashlib import sha256
from math import radians, cos, sin, asin, sqrt
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .models import BusinessCase
from .engine import monthly_forecast
from .proof import canonical


class EvidenceItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    assumption: str = Field(min_length=2, max_length=80)
    value: float = Field(ge=0, le=1e12)
    unit: str = Field(min_length=1, max_length=35)
    kind: Literal["synthetic", "founder_estimate", "observed", "published_statistic", "public_listing"]
    source_title: str = Field(default="", max_length=200)
    source_url: str | None = Field(default=None, max_length=2048)
    observed_on: date | None = None
    geography: str = Field(default="", max_length=120)
    sample_size: int | None = Field(default=None, ge=1, le=100_000_000)
    license: str | None = Field(default=None, max_length=160)
    notes: str = Field(default="", max_length=600)

    @model_validator(mode="after")
    def verify_provenance(self):
        if self.source_url is not None:
            u = urlparse(self.source_url)
            if u.scheme != "https" or not u.netloc or u.username or u.password:
                raise ValueError("Public evidence sources must use HTTPS without embedded credentials")
        if self.kind in {"observed", "published_statistic", "public_listing"}:
            if not self.source_title or not self.observed_on:
                raise ValueError("Non-hypothetical evidence requires a source title and observation date")
            if self.kind in {"published_statistic", "public_listing"} and not self.source_url:
                raise ValueError("Published statistics and public listings require a source URL")
        if self.observed_on and self.observed_on > date.today():
            raise ValueError("Observation date cannot be in the future")
        return self


class Competitor(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=2, max_length=150)
    category: str = Field(min_length=2, max_length=100)
    source_title: str = Field(min_length=3, max_length=180)
    source_url: str = Field(min_length=12, max_length=2048)
    observed_on: date
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    public_price: float | None = Field(default=None, ge=0, le=1e8)
    price_unit: str = Field(default="per comparable item", max_length=60)
    note: str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def validate_source(self):
        u = urlparse(self.source_url)
        if u.scheme != "https" or not u.netloc or u.username or u.password:
            raise ValueError("Competitor records need an HTTPS source URL")
        if self.observed_on > date.today():
            raise ValueError("Observation date cannot be in the future")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Latitude and longitude must either both be present or both absent")
        return self


class MarketReview(BaseModel):
    case: BusinessCase
    evidence: list[EvidenceItem] = Field(default_factory=list, max_length=200)
    competitors: list[Competitor] = Field(default_factory=list, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @model_validator(mode="after")
    def check_center(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Review center requires both latitude and longitude")
        return self


def _distance_km(a, b, c, d):
    earth_km = 6371.0088
    dl = radians(c - a)
    dn = radians(d - b)
    t = sin(dl/2)**2 + cos(radians(a))*cos(radians(c))*sin(dn/2)**2
    return earth_km * 2 * asin(min(1, sqrt(t)))


def review_market(req: MarketReview) -> dict:
    case, evidence, comps = req.case, req.evidence, req.competitors
    metrics = {"daily_orders", "price", "variable_cost", "fixed_cost", "marketing", "capital", "setup_cost", "price_elasticity", "competitor_multiplier"}
    by_metric = {k: [] for k in metrics}
    for item in evidence:
        if item.assumption in by_metric:
            by_metric[item.assumption].append(item)
    issues = []
    for field, values in by_metric.items():
        seen = [x for x in values if x.kind in {"observed", "published_statistic"}]
        if len(seen) > 1:
            low, high = min(x.value for x in seen), max(x.value for x in seen)
            if high > 0 and (high - low) / high > .25:
                issues.append({"assumption": field, "issue": "conflicting measured or published figures", "values": [x.value for x in seen]})
    competitor_rows=[]
    for comp in comps:
        row=comp.model_dump(mode="json")
        if req.latitude is not None and comp.latitude is not None:
            row["distance_km"] = round(_distance_km(req.latitude, req.longitude, comp.latitude, comp.longitude), 2)
        else:
            row["distance_km"] = None
        row["price_difference_pct"] = round((comp.public_price/case.price-1)*100,2) if comp.public_price is not None else None
        row["caveat"] = "Public presence/price does not establish competitor revenue, footfall, quality or share."
        competitor_rows.append(row)
    competitor_rows.sort(key=lambda x: (x["distance_km"] is None, x["distance_km"] if x["distance_km"] is not None else 1e9, x["name"].lower()))
    coverage={}
    for field in sorted(metrics):
        vals=by_metric[field]
        coverage[field]={"source_types":sorted({v.kind for v in vals}),"records":len(vals),
                         "has_observed_or_published":any(v.kind in {"observed", "published_statistic"} for v in vals),
                         "externally_verified":False,"model_value":getattr(case,field)}
    return {
        "ledger_sha256": sha256(canonical(req.model_dump(mode="json")).encode()).hexdigest(),
        "scope": "founder-supplied records, without independent provider verification",
        "evidence_authentication_status": "founder_submitted_not_independently_verified",
        "externally_verified_evidence_count": 0,
        "assumption_coverage": coverage,
        "competitors": competitor_rows,
        "competitor_count": len(comps),
        "conflicts": issues,
        "evidence_count": len(evidence),
        "unverified_assumptions": [k for k,v in coverage.items() if not v["has_observed_or_published"]],
        "interpretation": "Evidence is not automatically substituted into the financial model. Review scope, units and sampling first.",
    }


class EvidenceSelection(BaseModel):
    case: BusinessCase
    item: EvidenceItem
    confirm_update: bool = False


# Units intentionally narrow: a number recorded in 'per week' must not silently
# replace a rate expressed in 'per day'. The founder should convert it explicitly.
MODEL_UNITS={
    'daily_orders':'orders/day',
    'price':'INR/order',
    'variable_cost':'INR/order',
    'fixed_cost':'INR/month',
    'marketing':'INR/month',
    'capital':'INR',
    'setup_cost':'INR',
    'price_elasticity':'unitless',
    'competitor_multiplier':'multiplier',
}


def apply_source_record(req:EvidenceSelection)->dict:
    if not req.confirm_update:
        raise ValueError('Select and explicitly confirm the evidence update')
    item=req.item
    if item.assumption not in MODEL_UNITS:
        raise ValueError('This recorded metric cannot update the financial model')
    if item.unit.strip()!=MODEL_UNITS[item.assumption]:
        raise ValueError(f'Expected compatible units: {MODEL_UNITS[item.assumption]}')
    if item.kind in {'synthetic','public_listing'}:
        raise ValueError('Synthetic data and business listings cannot be promoted to numeric observed inputs')
    if item.kind=='founder_estimate':
        raise ValueError('Founder estimates can be edited in the model directly; evidence updates require an observed or published datum')
    before=req.case
    item_digest=sha256(canonical(item.model_dump(mode='json')).encode()).hexdigest()
    sources={**before.assumption_sources,
             item.assumption:{'basis':'reported_observation' if item.kind=='observed' else 'published_statistic',
                              'value':item.value,'source_title':item.source_title,
                              'source_digest_sha256':item_digest,
                              'method':'Founder-selected evidence record; authenticity unverified'}}
    revised=BusinessCase.model_validate({**before.model_dump(mode='json'),
                                         item.assumption:item.value,'assumption_sources':sources})
    prior=monthly_forecast(before)
    after=monthly_forecast(revised)
    return {
        'new_case':revised.model_dump(mode='json'),
        'assumption':item.assumption,
        'old_value':getattr(before,item.assumption),
        'new_value':item.value,
        'source':item.model_dump(mode='json'),
        'source_digest_sha256':item_digest,
        'old_closing_cash':prior['summary']['closing_cash'],
        'new_closing_cash':after['summary']['closing_cash'],
        'disclaimer':'A single sourced metric was updated; all other inputs retain their previous provenance, and external source authenticity is not independently established.',
    }
