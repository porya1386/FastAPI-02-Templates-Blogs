from sqlalchemy.orm import DeclarativeBase 
from sqlalchemy.ext.asyncio import async_sessionmaker , create_async_engine , AsyncSession
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./blog.db"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False, # recommended for async when a object expire try to load it lazy but kinda doesnt work so we do this
)


class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session