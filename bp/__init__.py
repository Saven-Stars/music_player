# 蓝图包：把所有蓝图集中导出，方便 app.py 统一注册
# 使用方式：from bp import auth_bp, music_bp

from .auth_bp import auth_bp
from .music_bp import music_bp
