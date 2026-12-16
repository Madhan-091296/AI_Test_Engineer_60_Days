"""ShopEasy web app: HTML pages for users and a JSON REST API (documented at /docs)."""
import asyncio
from contextlib import asynccontextmanager
from urllib.parse import quote

from fastapi import Body, Depends, FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from shopeasy_app import db, services, settings
from shopeasy_app.services import AppError

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init()                     # create the database with seed data on first start
    yield


app = FastAPI(
    lifespan=lifespan,
    title="ShopEasy API",
    version="1.0.0",
    description="REST API of the ShopEasy practice shop. Log in with POST /api/auth/login and send the token "
                "as `Authorization: Bearer <token>`.",
)
app.mount("/static", StaticFiles(directory=settings.ROOT / "static"), name="static")
templates = Jinja2Templates(directory=settings.ROOT / "templates")
SESSION_COOKIE = "session"


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


@app.exception_handler(AppError)
async def app_error(request: Request, exc: AppError):
    return JSONResponse(exc.to_dict(), status_code=exc.status)


@app.exception_handler(RequestValidationError)
async def request_error(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    field = str(first["loc"][-1]) if first.get("loc") else None
    return JSONResponse({"error": {"code": "invalid_request", "message": first.get("msg", "Invalid request."),
                                   "field": field}}, status_code=422)


# ---------------------------------------------------------------- who is calling?
def token_from(request: Request) -> str | None:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip()
    return request.cookies.get(SESSION_COOKIE)


def current_user(request: Request):
    return services.user_for_token(token_from(request))


def api_user(request: Request):
    user = current_user(request)
    if not user:
        raise AppError(401, "not_authenticated", "Log in first: send Authorization: Bearer <token>.")
    return user


def api_admin(user=Depends(api_user)):
    if user["role"] != "admin":
        raise AppError(403, "forbidden", "Only admins can do this.")
    return user


def page(request: Request, name: str, status: int = 200, **context):
    user = current_user(request)
    return templates.TemplateResponse(request, name, {"user": user, "bugs": settings.BUGS, **context},
                                      status_code=status)


def login_redirect(request: Request):
    return RedirectResponse(f"/login?next={quote(request.url.path)}", status_code=303)


# ---------------------------------------------------------------- pages
@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/products", status_code=303)


@app.get("/login", include_in_schema=False)
def login_page(request: Request, next: str = "/products"):
    return page(request, "login.html", next=next, error=None, email="")


@app.post("/login", include_in_schema=False)
def login_submit(request: Request, email: str = Form(""), password: str = Form(""), next: str = Form("/products")):
    try:
        result = services.login(email, password)
    except AppError as e:
        return page(request, "login.html", status=e.status, next=next, error=e.message, email=email)
    target = next if next.startswith("/") and not next.startswith("//") else "/products"
    response = RedirectResponse(target, status_code=303)
    response.set_cookie(SESSION_COOKIE, result["token"], httponly=True, samesite="lax",
                        max_age=settings.SESSION_HOURS * 3600)
    return response


@app.get("/register", include_in_schema=False)
def register_page(request: Request):
    return page(request, "register.html", error=None, field=None, form={})


@app.post("/register", include_in_schema=False)
def register_submit(request: Request, name: str = Form(""), email: str = Form(""), password: str = Form(""),
                    confirm: str = Form("")):
    form = {"name": name, "email": email}
    if password != confirm:
        return page(request, "register.html", status=422, error="Passwords do not match.", field="confirm", form=form)
    try:
        services.register(name, email, password)
    except AppError as e:
        return page(request, "register.html", status=e.status, error=e.message, field=e.field, form=form)
    return RedirectResponse("/login?registered=1", status_code=303)


@app.post("/logout", include_in_schema=False)
def logout(request: Request):
    token = token_from(request)
    if token:
        services.logout(token)
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE)
    return response


@app.get("/products", include_in_schema=False)
def products_page(request: Request):
    return page(request, "products.html", categories=services.CATEGORIES)


@app.get("/products/{product_id}", include_in_schema=False)
def product_page(request: Request, product_id: int):
    try:
        product = services.get_product(product_id)
    except AppError:
        return page(request, "not_found.html", status=404, message="We could not find that product.")
    return page(request, "product.html", product=product)


@app.get("/cart", include_in_schema=False)
def cart_page(request: Request):
    if not current_user(request):
        return login_redirect(request)
    return page(request, "cart.html")


@app.get("/checkout", include_in_schema=False)
def checkout_page(request: Request):
    user = current_user(request)
    if not user:
        return login_redirect(request)
    if not services.get_cart(user)["items"]:
        return RedirectResponse("/cart", status_code=303)
    return page(request, "checkout.html", states=services.STATES, banks=services.BANKS)


@app.get("/orders", include_in_schema=False)
def orders_page(request: Request):
    user = current_user(request)
    if not user:
        return login_redirect(request)
    return page(request, "orders.html", orders=services.list_orders(user))


@app.get("/orders/export.csv", include_in_schema=False)
def orders_export(request: Request):
    user = current_user(request)
    if not user:
        return login_redirect(request)
    return Response(services.orders_csv(user), media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="shopeasy-orders.csv"'})


@app.get("/orders/{number}", include_in_schema=False)
def order_page(request: Request, number: str):
    user = current_user(request)
    if not user:
        return login_redirect(request)
    try:
        order = services.get_order(user, number)
    except AppError:
        return page(request, "not_found.html", status=404, message="We could not find that order.")
    return page(request, "order.html", order=order, placed=request.query_params.get("placed") == "1")


@app.get("/profile", include_in_schema=False)
def profile_page(request: Request):
    if not current_user(request):
        return login_redirect(request)
    return page(request, "profile.html", error=None, saved=False)


@app.post("/profile/avatar", include_in_schema=False)
async def profile_avatar(request: Request, avatar: UploadFile = File(...)):
    user = current_user(request)
    if not user:
        return login_redirect(request)
    try:
        services.save_avatar(user, avatar.filename or "", avatar.content_type or "", await avatar.read())
    except AppError as e:
        return page(request, "profile.html", status=e.status, error=e.message, saved=False)
    return page(request, "profile.html", error=None, saved=True)


@app.get("/uploads/{name}", include_in_schema=False)
def uploaded(name: str):
    path = settings.UPLOAD_DIR / name
    if "/" in name or "\\" in name or not path.exists():
        return PlainTextResponse("Not found", status_code=404)
    return FileResponse(path)


@app.get("/admin", include_in_schema=False)
def admin_page(request: Request):
    user = current_user(request)
    if not user:
        return login_redirect(request)
    if user["role"] != "admin":
        return page(request, "forbidden.html", status=403)
    return page(request, "admin.html", categories=services.CATEGORIES)


@app.get("/help", include_in_schema=False)
def help_page(request: Request):
    return page(request, "help.html")


@app.get("/help/widget", include_in_schema=False)
def help_widget(request: Request):
    return templates.TemplateResponse(request, "help_widget.html", {})


@app.get("/terms", include_in_schema=False)
def terms_page(request: Request):
    return page(request, "terms.html")


# ---------------------------------------------------------------- API: health and auth
@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok", "version": app.version, "test_mode": settings.TEST_MODE, "bugs_mode": settings.BUGS}


@app.post("/api/auth/register", tags=["auth"], status_code=201)
def api_register(payload: dict = Body(..., examples=[{"name": "Asha Rao", "email": "new@shopeasy.test",
                                                       "password": "Passw0rd!"}])):
    return services.register(payload.get("name"), payload.get("email"), payload.get("password"))


@app.post("/api/auth/login", tags=["auth"])
def api_login(payload: dict = Body(..., examples=[{"email": "asha@shopeasy.test", "password": "Passw0rd!"}])):
    return services.login(payload.get("email"), payload.get("password"))


@app.post("/api/auth/logout", tags=["auth"], status_code=204)
def api_logout(request: Request, user=Depends(api_user)):
    services.logout(token_from(request))
    return Response(status_code=204)


@app.get("/api/me", tags=["auth"])
def api_me(user=Depends(api_user)):
    return services.public_user(user)


# ---------------------------------------------------------------- API: products
@app.get("/api/products", tags=["products"])
async def api_products(q: str = "", category: str = "", sort: str = "name_asc", page: int = 1):
    if settings.LATENCY_MS:
        await asyncio.sleep(settings.LATENCY_MS / 1000)
    return services.list_products(q, category, sort, page)


@app.get("/api/products/{product_id}", tags=["products"])
def api_product(product_id: int):
    return services.get_product(product_id)


@app.post("/api/products", tags=["products"], status_code=201)
def api_create_product(payload: dict = Body(...), admin=Depends(api_admin)):
    return services.create_product(payload)


@app.put("/api/products/{product_id}", tags=["products"])
def api_replace_product(product_id: int, payload: dict = Body(...), admin=Depends(api_admin)):
    return services.update_product(product_id, payload, partial=False)


@app.patch("/api/products/{product_id}", tags=["products"])
def api_patch_product(product_id: int, payload: dict = Body(...), admin=Depends(api_admin)):
    return services.update_product(product_id, payload, partial=True)


@app.delete("/api/products/{product_id}", tags=["products"], status_code=204)
def api_delete_product(product_id: int, admin=Depends(api_admin)):
    services.delete_product(product_id)
    return Response(status_code=204)


@app.post("/api/products/{product_id}/reviews", tags=["products"], status_code=201)
def api_add_review(product_id: int, payload: dict = Body(..., examples=[{"rating": 5, "comment": "Great!"}]),
                   user=Depends(api_user)):
    return services.add_review(user, product_id, payload.get("rating"), payload.get("comment"))


# ---------------------------------------------------------------- API: cart
@app.get("/api/cart", tags=["cart"])
def api_cart(user=Depends(api_user)):
    return services.get_cart(user)


@app.post("/api/cart/items", tags=["cart"], status_code=201)
def api_add_item(payload: dict = Body(..., examples=[{"product_id": 1, "quantity": 2}]), user=Depends(api_user)):
    product_id = payload.get("product_id")
    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise AppError(422, "invalid_product_id", "product_id must be a number.", "product_id")
    return services.add_to_cart(user, product_id, payload.get("quantity", 1))


@app.patch("/api/cart/items/{product_id}", tags=["cart"])
def api_set_quantity(product_id: int, payload: dict = Body(..., examples=[{"quantity": 3}]), user=Depends(api_user)):
    return services.set_quantity(user, product_id, payload.get("quantity"))


@app.delete("/api/cart/items/{product_id}", tags=["cart"])
def api_remove_item(product_id: int, user=Depends(api_user)):
    return services.remove_from_cart(user, product_id)


@app.post("/api/cart/coupon", tags=["cart"])
def api_apply_coupon(payload: dict = Body(..., examples=[{"code": "FIRST10"}]), user=Depends(api_user)):
    return services.apply_coupon(user, payload.get("code"))


@app.delete("/api/cart/coupon", tags=["cart"])
def api_remove_coupon(user=Depends(api_user)):
    return services.remove_coupon(user)


@app.put("/api/cart/delivery", tags=["cart"])
def api_delivery(payload: dict = Body(..., examples=[{"delivery": "express"}]), user=Depends(api_user)):
    return services.set_delivery(user, payload.get("delivery"))


# ---------------------------------------------------------------- API: orders
@app.post("/api/orders", tags=["orders"], status_code=201)
def api_place_order(payload: dict = Body(..., examples=[{
        "full_name": "Asha Rao", "phone": "9876543210", "address": "12 MG Road", "city": "Bengaluru",
        "state": "Karnataka", "pin": "560001", "payment_method": "upi", "upi_id": "asha@okbank"}]),
        user=Depends(api_user)):
    return services.place_order(user, payload)


@app.get("/api/orders", tags=["orders"])
def api_orders(user=Depends(api_user)):
    return services.list_orders(user)


@app.get("/api/orders/{number}", tags=["orders"])
def api_order(number: str, user=Depends(api_user)):
    return services.get_order(user, number)


@app.post("/api/orders/{number}/cancel", tags=["orders"])
def api_cancel(number: str, user=Depends(api_user)):
    return services.cancel_order(user, number)


@app.post("/api/orders/{number}/return", tags=["orders"])
def api_return(number: str, user=Depends(api_user)):
    return services.request_return(user, number)


@app.patch("/api/orders/{number}/status", tags=["orders"])
def api_order_status(number: str, payload: dict = Body(..., examples=[{"status": "Shipped"}]),
                     admin=Depends(api_admin)):
    return services.admin_set_status(admin, number, payload.get("status"))


# ---------------------------------------------------------------- API: test support (test mode only)
def test_mode_only():
    if not settings.TEST_MODE:
        raise AppError(404, "not_found", "Not found.")


@app.post("/api/test/reset", tags=["test support"], dependencies=[Depends(test_mode_only)])
def api_reset():
    """Put every user, product and order back to the seed data."""
    db.reset()
    return {"status": "reset"}


@app.post("/api/test/orders/{number}/delivered", tags=["test support"], dependencies=[Depends(test_mode_only)])
def api_backdate(number: str, days_ago: int = 0):
    """Mark an order Delivered `days_ago` days ago (to test the 14-day return window)."""
    services.backdate_delivery(number, days_ago)
    return {"status": "Delivered", "days_ago": days_ago}
