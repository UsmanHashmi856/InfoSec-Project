from decimal import Decimal
from typing import Annotated

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, StrictInt, field_validator

from mpc import PRIME
from protocol import run_local_demo

app = FastAPI(title='Secure Salary MPC API', version='1.0.0', description='Classroom integration API. The demo endpoint receives all three salaries centrally; it is not distributed MPC.')

class AggregateRequest(BaseModel):
    participant_salaries: Annotated[list[StrictInt], Field(min_length=3, max_length=3)]

    @field_validator('participant_salaries')
    @classmethod
    def validate_salaries(cls, values):
        if any(value < 0 or value >= PRIME for value in values):
            raise ValueError('Salaries must be non-negative and below the field prime.')
        if sum(values) >= PRIME:
            raise ValueError('Combined salary must be below the field prime.')
        return values

class AggregateResponse(BaseModel):
    participants: int
    total: int
    average: str
    protocol: str
    deployment_mode: str
    privacy_notice: str

@app.get('/health')
def health():
    return {'status': 'ok', 'service': 'secure-salary-mpc-api'}

@app.get('/v1/info')
def info():
    return {'protocol': 'Shamir Secret Sharing secure summation', 'participants': 3, 'threshold': 3, 'deployment_mode': 'single-process demonstration', 'distributed_participants': False, 'warning': 'All three inputs are processed by one API process.'}

@app.post('/v1/demo/aggregate', response_model=AggregateResponse)
def aggregate(request: AggregateRequest):
    try:
        total, average = run_local_demo(request.participant_salaries)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail='MPC calculation failed.') from exc
    return AggregateResponse(participants=3, total=total, average=str(Decimal(total) / Decimal(3)), protocol='Shamir Secret Sharing with authenticated encrypted share exchange', deployment_mode='single-process demonstration', privacy_notice='All inputs were supplied to one API process. This is not independent participant privacy.')
