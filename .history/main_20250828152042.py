from models import Base
from database import engine
import models, database
from routers import auth_router


models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Finance FastAPI")

app.include_router(auth_router.router)
