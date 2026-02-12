import os
from django import setup as django_setup

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"

django_setup()

from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt
from passlib.context import CryptContext
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from contextlib import asynccontextmanager

from schemas import UserCreate, Token, BlockOut, PaginatedBlocks, ProviderOut
from core.models import Block, Provider
from core.settings import AU_SECRET_KEY, COIN_MARKET_CAP_KEY
from tasks import sync_btc_task, sync_eth_task


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
django_setup()


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def init_default_providers():
    if not await Provider.objects.filter(currency="BTC").aexists():
        await Provider.objects.acreate(
            name="Default BTC Provider",
            api_key=COIN_MARKET_CAP_KEY,
            currency="BTC"
        )
        print("Default BTC Provider created.")

    if not await Provider.objects.filter(currency="ETH").aexists():
        await Provider.objects.acreate(
            name="Default ETH Provider",
            currency="ETH"
        )
        print("Default ETH Provider created.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_default_providers()
    except Exception as e:
        print(f"Error during providers initialization: {e}")

    scheduler = AsyncIOScheduler()

    scheduler.add_job(
        sync_btc_task,
        'interval',
        minutes=1,
        id='sync_btc_job',
        replace_existing=True
    )

    scheduler.add_job(
        sync_eth_task,
        'interval',
        minutes=1,
        id='sync_eth_job',
        replace_existing=True
    )

    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title="Crypto API", lifespan=lifespan)


async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, AU_SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    user = await User.objects.filter(username=username).afirst()
    if user is None:
        raise credentials_exception
    return user


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, AU_SECRET_KEY, algorithm=ALGORITHM)


@app.post("/register", status_code=201)
async def register(user_in: UserCreate):
    if User.objects.filter(username=user_in.username).exists():
        raise HTTPException(status_code=400, detail="Користувач вже існує")

    User.objects.create(
        username=user_in.username,
        password=make_password(user_in.password),
        is_active=True
    )
    return {"msg": "Created"}


@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = User.objects.filter(username=form_data.username).first()
    if not user or not check_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/providers", response_model=List[ProviderOut])
async def list_providers(current_user: User = Depends(get_current_user)):
    return [p async for p in Provider.objects.all()]


@app.get("/api/blocks", response_model=PaginatedBlocks)
async def get_blocks(
    currency: Optional[str] = None,
    provider_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user)
):
    qs = Block.objects.select_related('provider').all().order_by('-saved_at')

    if currency:
        qs = qs.filter(provider__currency__iexact=currency)
    if provider_id:
        qs = qs.filter(provider_id=provider_id)

    offset = (page - 1) * size
    results = []
    async for b in qs[offset : offset + size]:
        results.append({
            "id": b.id,
            "currency": b.currency,
            "block_number": b.block_number,
            "provider": b.provider.name if b.provider else None,
            "created_at_provider": b.created_at_provider,
            "saved_at": b.saved_at
        })
    return {"page": page, "size": size, "results": results}


@app.get("/api/blocks/detail", response_model=BlockOut)
async def get_block_by_params(currency: str, number: int, current_user: User = Depends(get_current_user)):
    block = await Block.objects.filter(
        provider__currency=currency,
        block_number=number,
    ).select_related('currency', 'provider').first()

    if not block:
        raise HTTPException(status_code=404, detail="Block not found")

    return {
        "id": block.id,
        "currency": block.currency,
        "block_number": block.block_number,
        "provider": block.provider.name if block.provider else None,
        "created_at_provider": block.created_at_provider,
        "saved_at": block.saved_at
    }


@app.get("/api/blocks/{block_id}", response_model=BlockOut)
async def get_block_by_id(block_id: int, current_user: User = Depends(get_current_user)):
    try:
        b = await Block.objects.select_related('provider').aget(id=block_id)
        return {
            "id": b.id,
            "currency": b.currency,
            "block_number": b.block_number,
            "provider": b.provider.name if b.provider else None,
            "created_at_provider": b.created_at_provider,
            "saved_at": b.saved_at
        }
    except Block.DoesNotExist:
        raise HTTPException(status_code=404, detail="Block ID not found")