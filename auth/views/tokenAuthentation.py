import jwt
from fastapi import Request
from bson import ObjectId
from core.config import jwt_settings
from starlette.responses import JSONResponse
from core.database import admin_collection
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.datastructures import MutableHeaders
from starlette.routing import Match

class AccessTokenAuthenticatorMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip OPTIONS requests and excluded paths
        origin = request.headers.get('origin', '*')
        cors_headers = {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Authorization, Content-Type, token",
            "Access-Control-Allow-Credentials": "true"
        }
        try:
            if request.method == "OPTIONS":
                return JSONResponse(
                    status_code=200,
                    content={},
                    headers=cors_headers
                )
            
            route_found = False
            for route in request.app.router.routes:
                match, _ = route.matches(request.scope)
                if match == Match.FULL:
                    route_found = True
                    break

            if not route_found:
                return JSONResponse({"msg": "Not Found"}, status_code=404, headers=cors_headers)
            
            excluded_paths = [
                "/thumbnails",
                "/genreIcon",
                "/admin/register",
                "/admin/login",
                "/docs",
                "/redoc",
                "/openapi.json"
            ]
            
            if any(request.url.path.startswith(path) for path in excluded_paths):
                return await call_next(request)
            if request.url.path in excluded_paths:
                return await call_next(request)

            # Extract token from Authorization header or token header
            token = None
            auth_header = request.headers.get("authorization")
            token_header = request.headers.get("token")
            if auth_header:
                if auth_header.lower().startswith("bearer "):
                    token = auth_header[7:]
                else:
                    token = auth_header
            elif token_header:
                token = token_header

            # Propagate token to 'token' header if missing
            if token and not token_header:
                headers = MutableHeaders(request.headers)
                headers["token"] = token
                request._headers = headers
                # Update scope headers for ASGI
                new_headers = []
                for key, value in headers.items():
                    new_headers.append((key.lower().encode(), value.encode()))
                request.scope["headers"] = new_headers

            if not token:
                return JSONResponse(
                    {"msg": "Token not present"}, 
                    status_code=401,
                    headers=cors_headers  # Add CORS headers
                )
            
            try:
                decoded_token = jwt.decode(
                    token, jwt_settings.SUGAR_VALUE, algorithms=["HS256"]
                )
                request.state.userId = decoded_token.get("_id")
                user = await admin_collection.find_one({"_id": ObjectId(request.state.userId)})
                if not user:
                    return JSONResponse({"msg": "no user found"}, status_code=401, headers=cors_headers)
                
                request.state.role = user.get("role")
                request.state.permissions = user.get("permissions", [])
                
                superadmin_only_paths = [
                        "/admin/delete/{id}",
                        "/admin/edit/{id}",
                        "/admin/getid/{id}",
                        # "/admin/getall",
                        "/admin/registerAdmin",
                    ]
                if any(request.url.path.startswith(p) for p in superadmin_only_paths):
                    if str(request.state.role or "").lower() != "superadmin":
                        return JSONResponse({"msg": "Access denied."}, status_code=403, headers=cors_headers)
                if request.method.upper() not in request.state.permissions:
                    return JSONResponse({"msg": "You do not have permission"}, status_code=403, headers=cors_headers)
            except jwt.ExpiredSignatureError:
                return JSONResponse({"msg": "Token has expired"}, status_code=401, headers=cors_headers)
            except jwt.InvalidTokenError:
                return JSONResponse({"msg": "Invalid token"}, status_code=401, headers=cors_headers)
            except Exception as e:
                return JSONResponse(
                    {"msg": "Something went wrong", "error": str(e)}, status_code=500, headers=cors_headers
                )

            response = await call_next(request)
            return response

        except Exception as e:
            return JSONResponse(
                {"msg": "Something went wrong", "error": str(e)},
                status_code=500,
                headers=cors_headers
            )