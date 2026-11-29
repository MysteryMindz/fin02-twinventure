"""Pilot CSV validation and transparent Gamma-Poisson order-rate update."""
from __future__ import annotations
import csv, io, hashlib, json, datetime
from scipy.stats import gamma
from .models import BusinessCase

VALID_SOURCES={'synthetic','observed','founder_estimate'}

def preview(c:BusinessCase,csv_text:str,prior_exposure_days:float=5)->dict:
    f=io.StringIO(csv_text)
    try:reader=csv.DictReader(f,strict=True)
    except csv.Error as e:raise ValueError(str(e)) from e
    required={'date','orders','open_day','source_type'}
    if not required.issubset(set(reader.fieldnames or [])):raise ValueError(f'Missing required CSV columns: {sorted(required-set(reader.fieldnames or []))}')
    if len(reader.fieldnames or []) != len(required) or set(reader.fieldnames or []) != required:
        raise ValueError('CSV must contain exactly these columns once: date, orders, open_day, source_type')
    seen=set(); dates=[]; total=0; days=0; sources=set()
    try:
        for idx,row in enumerate(reader,2):
            if idx>20001: raise ValueError('Maximum 20,000 rows')
            try:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError('row must contain exactly four fields')
                date=datetime.date.fromisoformat(str(row['date']))
                if date > datetime.date.today(): raise ValueError('date cannot be in the future')
                orders=int(row['orders']); flag=row['open_day'].strip()
                src=row['source_type'].strip()
                if orders<0 or flag not in {'0','1'} or src not in VALID_SOURCES:raise ValueError('invalid orders, open_day, or source_type')
                if flag=='0' and orders!=0:raise ValueError('closed day must have zero orders')
                if date in seen:raise ValueError('duplicate date')
                seen.add(date); dates.append(date)
                days+=int(flag);total+=orders;sources.add(src)
            except Exception as e:raise ValueError(f'CSV row {idx}: {e}') from e
    except csv.Error as e:raise ValueError(f'Malformed CSV: {e}') from e
    if not dates or days<1:raise ValueError('At least one open day required')
    prior_shape=max(c.daily_orders,0.01)*prior_exposure_days
    posterior_shape=prior_shape+total
    posterior_rate=prior_exposure_days+days
    new_rate=posterior_shape/posterior_rate
    low=float(gamma.ppf(.10,a=posterior_shape,scale=1/posterior_rate))
    high=float(gamma.ppf(.90,a=posterior_shape,scale=1/posterior_rate))
    warnings=[]
    if days<14:warnings.append('Fewer than 14 open days; evidence may not represent ordinary demand.')
    if 'synthetic' in sources:warnings.append('Synthetic observations are NOT real customer validation.')
    if len(sources)>1:warnings.append('Mixed source types; split datasets before using for external decisions.')
    if min(dates).weekday()==max(dates).weekday() and days>1:warnings.append('Check whether the sample contains representative weekdays.')
    warnings.append('Stockouts, holidays and unobserved exposure can bias this update; the Gamma-Poisson model assumes comparable daily counts.')
    return {"raw_hash":hashlib.sha256(csv_text.encode()).hexdigest(),"rows":len(dates),"open_days":days,"total_orders":total,"first_date":min(dates).isoformat(),"last_date":max(dates).isoformat(),"sources":sorted(sources),"prior_daily_orders":c.daily_orders,"observed_mean_open_day":round(total/days,3),"suggested_daily_orders":round(new_rate,3),"posterior_p10_p90":[round(low,3),round(high,3)],"posterior_parameters":{"shape":round(posterior_shape,5),"rate":round(posterior_rate,5)},"warnings":warnings,"method":"Gamma-Poisson prior-posterior update using prior_exposure_days and observed open days"}
