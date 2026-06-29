import os

# Paths 
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR   = os.path.join(BASE_DIR, "data")
LOGS_DIR   = os.path.join(BASE_DIR, "logs")

DATASET_PATH = os.path.join(DATA_DIR, "dataset.csv")
LOG_PATH     = os.path.join(LOGS_DIR, "app.log")

# Dataset column names
COL_TECH      = "TECH"
COL_CATEGORY  = "CATEGORY"
COL_KPI_NAME  = "KPI NAME"
COL_DATE      = "Date"
COL_UNIT      = "UNIT OF MEASUREMENT"
COL_TIME_GRA  = "TIME GRANULARITY"
COL_NET_GRA   = "NETWORK ELEMENT GRANULARITY"

# Telecom circle codes present as columns in the dataset
CIRCLE_COLUMNS = [
    "APR", "ASM", "BIH", "CHN", "DEL", "GUJ", "HAR", "HPR",
    "JNK", "KAR", "KER", "KOL", "MAH", "MPCG", "MUM", "NES",
    "ODI", "PNB", "RAJ", "ROB", "TNC", "UPE", "UPW",
]

# Flask / FastAPI
API_HOST = "0.0.0.0"
API_PORT = 5000

# Logging
LOG_FORMAT  = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_DATEFMT = "%Y-%m-%d %H:%M:%S"
LOG_LEVEL   = "DEBUG"   # change to "INFO" for production
