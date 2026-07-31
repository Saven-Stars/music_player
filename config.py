# 配置文件

username = "root"
password = "rRrMdwhFIsPryhHyZbTCAmNRaJerPNwh"
host = "mysql.railway.internal"
port = 3306
database = "music_player"

SQLALCHEMY_DATABASE_URI = (
    f'mysql+pymysql://'
    f'{username}:{password}@'
    f'{host}:{port}/'
    f'{database}?charset=utf8mb4'
)
SQLALCHEMY_TRACK_MODIFICATIONS = False
SECRET_KEY = "AAA"

SESSION_COOKIE_SAMESITE = "None"
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True



