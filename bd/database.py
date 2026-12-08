import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

sqliteName = "movies.sqlite"
base_dir = os.path.dirname(os.path.realpath(__file__))
sqlite_url = f"sqlite:///{os.path.join(base_dir, sqliteName)}"

# Datos de conexión de Clever Cloud (MySQL)
CLEVER_USER = "ueknza9y8r3b1df8"
CLEVER_HOST = "bugmnnzcsyj464ktugl5-mysql.services.clever-cloud.com"
CLEVER_PORT = "3306"
CLEVER_DB = "bugmnnzcsyj464ktugl5"
CLEVER_PASSWORD = os.getenv("CLEVER_PASSWORD", "OsfxcPWEfgqJYSDO4n2G")

clever_url = (
    f"mysql+pymysql://{CLEVER_USER}:{CLEVER_PASSWORD}"
    f"@{CLEVER_HOST}:{CLEVER_PORT}/{CLEVER_DB}"
)

# Prioridad: 1) DATABASE_URL (Render), 2) Clever Cloud si hay contraseña, 3) SQLite local
databaseUrl = os.getenv("DATABASE_URL")

if not databaseUrl:
    if CLEVER_PASSWORD != "OsfxcPWEfgqJYSDO4n2G":
        databaseUrl = clever_url
    else:
        databaseUrl = sqlite_url

# Normaliza mysql:// a mysql+pymysql:// por si el proveedor da ese formato
if databaseUrl.startswith("mysql://"):
    databaseUrl = databaseUrl.replace("mysql://", "mysql+pymysql://", 1)

if databaseUrl.startswith("sqlite"):
    engine = create_engine(
        databaseUrl,
        echo=True,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        databaseUrl,
        echo=False,
        pool_pre_ping=True,
        pool_recycle=280,
    )

Session = sessionmaker(bind=engine)
Base = declarative_base()