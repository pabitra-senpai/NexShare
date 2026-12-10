from aiohttp import web

routes = web.RouteTableDef()

HEALTH_PAGE = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>NexShare Health</title></head>
<body style="background:#000;color:#39ff14;display:flex;align-items:center;
             justify-content:center;height:100vh;margin:0;font:2rem sans-serif;">
    <h1>Bot is Running</h1>
</body>
</html>"""


@routes.get("/", allow_head=True)
async def root_route_handler(request):
    return web.Response(text=HEALTH_PAGE, content_type="text/html")


@routes.get("/healthz")
async def healthz_handler(request):
    from database.database import is_healthy

    return web.json_response(
        {"status": "ok" if await is_healthy() else "degraded"}
    )
