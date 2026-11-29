"""Reproducible model receipts, not claims of real-world authenticity."""
import hashlib,json
from .models import BusinessCase,Shock,MODEL_VERSION
from .simulation import simulate
from .engine import monthly_forecast

def canonical(data):
    # Normalize numerically equal int/float values across Pydantic round-trips.
    def normalize(x):
        if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
        if isinstance(x,list):return [normalize(v) for v in x]
        if isinstance(x,float) and x.is_integer():return int(x)
        return x
    return json.dumps(normalize(data),sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def digest(data):return hashlib.sha256(canonical(data).encode('utf-8')).hexdigest()

def create_proof(c:BusinessCase,s:Shock,seed:int,runs:int):
    body={"proof_version":"1.0","model_version":MODEL_VERSION,"case":json.loads(c.model_dump_json()),"shock":json.loads(s.model_dump_json()),"seed":seed,"runs":runs,"forecast_summary":monthly_forecast(c,s)['summary'],"simulation_summary":simulate(c,s,seed=seed,runs=runs)['summary'],"limitations":["Model conditional on supplied assumptions and not externally calibrated","Core assumes same-month settlement, excludes tax and financing schedules","Hash detects alterations but provides no cryptographic authenticity or proof of source validity"]}
    return {**body,"digest_sha256":digest(body)}

def verify_proof(proof:dict):
    expected=proof.get('digest_sha256','')
    body={k:v for k,v in proof.items() if k!='digest_sha256'}
    consistent=digest(body)==expected
    if not consistent:return {"valid":False,"digest_valid":False,"recomputed":False,"reason":"Digest mismatch"}
    if body.get('model_version')!=MODEL_VERSION:return {"valid":False,"digest_valid":True,"recomputed":False,"reason":"Different engine version; replay unavailable"}
    c=BusinessCase.model_validate(body['case']);s=Shock.model_validate(body['shock'])
    actual=create_proof(c,s,body['seed'],body['runs'])
    # Pre-funnel receipts did not serialize this later optional metadata field.
    if 'customer_segments' not in body['case']:
        actual['case'].pop('customer_segments',None)
    if 'assumption_sources' not in body['case']:
        actual['case'].pop('assumption_sources',None)
    match=digest({k:v for k,v in actual.items() if k!='digest_sha256'})==expected
    return {"valid":match,"digest_valid":True,"recomputed":True,"reason":"Matched" if match else "Replay output differs"}
