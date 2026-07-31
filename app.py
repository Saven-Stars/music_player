from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app, supports_credentials=True)

from ex import *
import model
app.config.from_pyfile("config.py")
db.init_app(app)
mg.init_app(app, db)

from bp.auth_bp import auth_bp
from bp.music_bp import music_bp
app.register_blueprint(auth_bp)
app.register_blueprint(music_bp)


@app.route('/')
def index():
    return "🎵 音乐播放器后端运行正常"


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5100)
