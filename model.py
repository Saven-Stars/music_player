from ex import db
from datetime import datetime


class User(db.Model):
    """用户表"""
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(100), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.now)

    # 关联：用户的所有收藏记录
    favorites = db.relationship('Favorite', back_populates='user', cascade='all,delete')
    # 关联：用户的所有播放列表
    playlists = db.relationship('Playlist', back_populates='user', cascade='all,delete')


class Music(db.Model):
    """音乐表"""
    __tablename__ = "music"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)          # 歌曲名
    artist = db.Column(db.String(100), default='未知歌手')       # 歌手
    album = db.Column(db.String(100), default='未知专辑')        # 专辑
    url = db.Column(db.String(500), nullable=False)            # 音频文件的网络地址（mp3等）
    cover = db.Column(db.String(500), default='')              # 专辑封面图片地址
    duration = db.Column(db.Float, default=0)                  # 歌曲时长（单位：秒）
    category = db.Column(db.String(50), default='流行')         # 音乐分类（流行、摇滚、电子等）
    play_count = db.Column(db.Integer, default=0)              # 播放次数
    create_time = db.Column(db.DateTime, default=datetime.now)

    # 关联：被哪些用户收藏了
    favorites = db.relationship('Favorite', back_populates='music')
    # 关联：出现在哪些播放列表项中
    playlist_items = db.relationship('PlaylistItem', back_populates='music')


class Favorite(db.Model):
    """收藏表：记录哪个用户收藏了哪首歌"""
    __tablename__ = "favorite"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)       # 用户ID（外键）
    music_id = db.Column(db.Integer, db.ForeignKey('music.id'), nullable=False)   # 音乐ID（外键）
    create_time = db.Column(db.DateTime, default=datetime.now)

    # 反向关联：通过 favorite.user 直接拿到用户对象
    user = db.relationship('User', back_populates='favorites')
    # 反向关联：通过 favorite.music 直接拿到音乐对象
    music = db.relationship('Music', back_populates='favorites')


class Playlist(db.Model):
    """播放列表表"""
    __tablename__ = "playlist"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)       # 所属用户ID
    name = db.Column(db.String(100), nullable=False)           # 列表名称（如"我的最爱"）
    description = db.Column(db.String(500), default='')        # 列表描述文字
    cover = db.Column(db.String(500), default='')              # 列表封面图片地址
    create_time = db.Column(db.DateTime, default=datetime.now)

    # 关联：这个列表的创建者
    user = db.relationship('User', back_populates='playlists')
    # 关联：列表里的所有音乐项
    items = db.relationship('PlaylistItem', back_populates='playlist', cascade='all,delete')


class PlaylistItem(db.Model):
    """播放列表项表：记录每个列表里有哪些音乐"""
    __tablename__ = "playlist_item"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    playlist_id = db.Column(db.Integer, db.ForeignKey('playlist.id'), nullable=False)  # 所属列表ID
    music_id = db.Column(db.Integer, db.ForeignKey('music.id'), nullable=False)        # 音乐ID
    sort_order = db.Column(db.Integer, default=0)              # 排序序号（数字越小越靠前）
    create_time = db.Column(db.DateTime, default=datetime.now)

    # 反向关联：通过 item.playlist 拿到所属列表
    playlist = db.relationship('Playlist', back_populates='items')
    # 反向关联：通过 item.music 拿到具体音乐信息
    music = db.relationship('Music', back_populates='playlist_items')
