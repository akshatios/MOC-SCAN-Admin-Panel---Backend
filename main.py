from fastapi import FastAPI
from core.routes import api_router
from auth.views.tokenAuthentation import AccessTokenAuthenticatorMiddleware
# from auth.views.tokenauthentationDescope import DescopeAuthMiddleware
from helping_function.allowedHostMiddleware import AllowedHostsMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os

os.makedirs("uploads/genreImage", exist_ok=True)

app = FastAPI()
allowed_hosts=["*"]

app.add_middleware(AccessTokenAuthenticatorMiddleware)
app.add_middleware(AllowedHostsMiddleware, allowed_hosts)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "https://kxzqv3lc-5173.inc1.devtunnels.ms",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# app.add_middleware(DescopeAuthMiddleware)

app.include_router(api_router)
