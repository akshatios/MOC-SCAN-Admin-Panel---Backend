from fastapi import Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import admin_collection
from auth.views.checkToken import checkToken


async def delete_admin(request: Request, id: str, 
                       token: str = Depends(checkToken)
                       ):
    try:
        # Validate ObjectId
        if not ObjectId.is_valid(id):
            raise HTTPException(status_code=400, detail="Invalid admin ID")

        # Check if the admin exists
        admin = await admin_collection.find_one({"_id": ObjectId(id)})
        if not admin:
            return JSONResponse(status_code=404, content={"msg": "Admin not found"})
        role_val = admin.get("role", "")
        if isinstance(role_val, str) and role_val.lower() == "Superadmin":
            return JSONResponse(
                status_code=400,
                content={"msg": "Cannot delete an Superadmin account"}
            )

        # Delete the admin from the collection
        await admin_collection.delete_one({"_id": ObjectId(id)})

        return JSONResponse(content={"msg": "Admin deleted successfully"}, status_code=200)

    except Exception as e:
        return JSONResponse(
            content={"msg": "Something went wrong while deleting admin", "error": str(e)},
            status_code=500
        )