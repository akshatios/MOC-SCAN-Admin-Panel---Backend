from motor.motor_asyncio import AsyncIOMotorClient as MongoClient
from core.config import db_settings

# Globals to be populated on startup
client = MongoClient(db_settings.CONNECTION_STRING)

client_shubham = MongoClient(db_settings.CONNECTION_STRING_SHUBHAM)

db = client.get_database(db_settings.DB_NAME)

db_shubham = client_shubham.get_database(db_settings.DB_NAME_SHUBHAM)


admin_collection = db.admins
operators_collection = db.operators
task_collection = db.tasks
document_collection = db.document
booklet_collection = db.booklets

courses_collection = db_shubham.courses
subjects_collection = db_shubham.subjects
courses_schemas_relation_collection = db_shubham.courseschemarelations
schemas_collection = db_shubham.schemas