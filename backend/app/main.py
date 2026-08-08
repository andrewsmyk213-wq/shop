from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.addresses import router as addresses_router
from app.api.v1.admin.categories import router as admin_categories_router
from app.api.v1.admin.orders import router as admin_orders_router
from app.api.v1.admin.products import router as admin_products_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cart import router as cart_router
from app.api.v1.categories import router as categories_router
from app.api.v1.health import router as health_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
from app.api.v1.users import router as users_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(categories_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(cart_router, prefix="/api/v1")
app.include_router(addresses_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(admin_products_router, prefix="/api/v1/admin")
app.include_router(admin_categories_router, prefix="/api/v1/admin")
app.include_router(admin_orders_router, prefix="/api/v1/admin")
