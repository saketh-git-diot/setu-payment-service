from fastapi import FastAPI,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from .database import Base,engine,SessionLocal
from .models import Merchant,Transaction,Event
from .schemas import EventCreate

Base.metadata.create_all(bind=engine)
app=FastAPI(title='Setu Payment Service')

def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()

@app.get('/')
def root():
    return {'status':'ok'}

@app.post('/events')
def ingest(payload:EventCreate, db:Session=Depends(get_db)):
    if db.query(Event).filter(Event.event_id==payload.event_id).first():
        return {'message':'duplicate ignored'}
    merchant=db.query(Merchant).filter(Merchant.merchant_id==payload.merchant_id).first()
    if not merchant:
        db.add(Merchant(merchant_id=payload.merchant_id, merchant_name=payload.merchant_name))
    txn=db.query(Transaction).filter(Transaction.transaction_id==payload.transaction_id).first()
    if not txn:
        txn=Transaction(transaction_id=payload.transaction_id, merchant_id=payload.merchant_id, amount=payload.amount, currency=payload.currency)
        db.add(txn)
        db.flush()
    if payload.event_type=='payment_processed':
        txn.payment_status='processed'
    elif payload.event_type=='payment_failed':
        txn.payment_status='failed'
    elif payload.event_type=='payment_initiated':
        txn.payment_status='initiated'
    elif payload.event_type=='settled':
        txn.settlement_status='settled'
    db.add(Event(event_id=payload.event_id, transaction_id=payload.transaction_id, event_type=payload.event_type, timestamp=payload.timestamp))
    db.commit()
    return {'message':'event ingested'}

@app.get('/transactions')
def transactions(merchant_id:str|None=None,status:str|None=None,page:int=1,limit:int=10,db:Session=Depends(get_db)):
    q=db.query(Transaction)
    if merchant_id: q=q.filter(Transaction.merchant_id==merchant_id)
    if status: q=q.filter(Transaction.payment_status==status)
    return q.offset((page-1)*limit).limit(limit).all()

@app.get('/transactions/{transaction_id}')
def details(transaction_id:str, db:Session=Depends(get_db)):
    txn=db.query(Transaction).filter(Transaction.transaction_id==transaction_id).first()
    if not txn: raise HTTPException(404,'Not found')
    events=db.query(Event).filter(Event.transaction_id==transaction_id).all()
    return {'transaction':txn,'events':events}
