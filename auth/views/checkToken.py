from fastapi import Header
async def checkToken(token: str = Header(..., description="User authentication token")):
    return token
        