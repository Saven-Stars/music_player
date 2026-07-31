from flask import Blueprint, request, jsonify, session
from model import Music, Favorite, Playlist, PlaylistItem
from ex import db

music_bp = Blueprint('music', __name__)


# ========== 辅助函数 ==========

def format_music(music):
    """把 Music 对象转成字典"""
    return {
        "id": music.id,
        "title": music.title,
        "artist": music.artist,
        "album": music.album,
        "url": music.url,
        "cover": music.cover,
        "duration": music.duration,
        "category": music.category,
        "play_count": music.play_count
    }


# ========== 音乐列表 ==========

@music_bp.route('/list')
def get_music_list():
    """获取音乐列表（支持分类筛选、关键词搜索）"""
    category = request.args.get('category', '')
    keyword = request.args.get('keyword', '')

    query = Music.query

    if category:
        query = query.filter(Music.category == category)

    if keyword:
        like = f'%{keyword}%'
        query = query.filter(db.or_(Music.title.like(like), Music.artist.like(like)))

    music_list = query.order_by(Music.id.desc()).all()
    result = [format_music(m) for m in music_list]
    return jsonify({"code": 1, "data": result})


@music_bp.route('/categories')
def get_categories():
    """获取所有分类"""
    categories = db.session.query(Music.category).distinct().all()
    result = [c[0] for c in categories if c[0]]
    return jsonify({"code": 1, "data": result})


# ========== 收藏 ==========

@music_bp.route('/favorite/list')
def get_favorite_list():
    """获取收藏列表"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    favorites = Favorite.query.filter_by(user_id=user_id).order_by(Favorite.create_time.desc()).all()

    result = []
    for fav in favorites:
        music = Music.query.get(fav.music_id)
        if music:
            d = format_music(music)
            d['favorite_id'] = fav.id
            result.append(d)

    return jsonify({"code": 1, "data": result})


@music_bp.route('/favorite/add', methods=['POST'])
def add_favorite():
    """添加收藏"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    data = request.get_json()
    music_id = data.get('music_id')

    if not music_id:
        return jsonify({"code": 0, "msg": "参数错误"})

    if Favorite.query.filter_by(user_id=user_id, music_id=music_id).first():
        return jsonify({"code": 0, "msg": "已收藏"})

    fav = Favorite(user_id=user_id, music_id=music_id)
    db.session.add(fav)
    db.session.commit()

    return jsonify({"code": 1, "msg": "收藏成功", "data": fav.id})


@music_bp.route('/favorite/remove', methods=['POST'])
def remove_favorite():
    """取消收藏"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    data = request.get_json()
    music_id = data.get('music_id')

    fav = Favorite.query.filter_by(user_id=user_id, music_id=music_id).first()
    if not fav:
        return jsonify({"code": 0, "msg": "未收藏该音乐"})

    db.session.delete(fav)
    db.session.commit()

    return jsonify({"code": 1, "msg": "取消收藏成功"})


# ========== 播放列表 ==========

@music_bp.route('/playlist/list')
def get_playlist_list():
    """获取播放列表"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    playlists = Playlist.query.filter_by(user_id=user_id).order_by(Playlist.create_time.desc()).all()

    result = []
    for pl in playlists:
        count = PlaylistItem.query.filter_by(playlist_id=pl.id).count()
        result.append({
            "id": pl.id,
            "name": pl.name,
            "description": pl.description,
            "cover": pl.cover,
            "music_count": count
        })

    return jsonify({"code": 1, "data": result})


@music_bp.route('/playlist/create', methods=['POST'])
def create_playlist():
    """创建播放列表"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    data = request.get_json()
    name = data.get('name', '').strip()
    description = data.get('description', '').strip()

    if not name:
        return jsonify({"code": 0, "msg": "列表名称不能为空"})

    pl = Playlist(user_id=user_id, name=name, description=description)
    db.session.add(pl)
    db.session.commit()

    return jsonify({"code": 1, "msg": "创建成功", "data": {"id": pl.id, "name": pl.name}})


@music_bp.route('/playlist/delete/<int:playlist_id>', methods=['POST'])
def delete_playlist(playlist_id):
    """删除播放列表"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    pl = Playlist.query.filter_by(id=playlist_id, user_id=user_id).first()
    if not pl:
        return jsonify({"code": 0, "msg": "播放列表不存在"})

    db.session.delete(pl)
    db.session.commit()

    return jsonify({"code": 1, "msg": "删除成功"})


@music_bp.route('/playlist/detail/<int:playlist_id>')
def get_playlist_detail(playlist_id):
    """获取播放列表详情"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    pl = Playlist.query.filter_by(id=playlist_id, user_id=user_id).first()
    if not pl:
        return jsonify({"code": 0, "msg": "播放列表不存在"})

    items = PlaylistItem.query.filter_by(playlist_id=playlist_id).order_by(PlaylistItem.sort_order).all()
    musics = []
    for item in items:
        music = Music.query.get(item.music_id)
        if music:
            d = format_music(music)
            d['playlist_item_id'] = item.id
            musics.append(d)

    return jsonify({
        "code": 1,
        "data": {
            "id": pl.id,
            "name": pl.name,
            "description": pl.description,
            "cover": pl.cover,
            "musics": musics
        }
    })


@music_bp.route('/playlist/add_music', methods=['POST'])
def add_music_to_playlist():
    """添加音乐到播放列表"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    data = request.get_json()
    playlist_id = data.get('playlist_id')
    music_id = data.get('music_id')

    if not playlist_id or not music_id:
        return jsonify({"code": 0, "msg": "参数错误"})

    pl = Playlist.query.filter_by(id=playlist_id, user_id=user_id).first()
    if not pl:
        return jsonify({"code": 0, "msg": "播放列表不存在"})

    if PlaylistItem.query.filter_by(playlist_id=playlist_id, music_id=music_id).first():
        return jsonify({"code": 0, "msg": "音乐已在列表中"})

    max_order = db.session.query(db.func.max(PlaylistItem.sort_order)).filter_by(playlist_id=playlist_id).scalar() or 0

    item = PlaylistItem(playlist_id=playlist_id, music_id=music_id, sort_order=max_order + 1)
    db.session.add(item)
    db.session.commit()

    return jsonify({"code": 1, "msg": "添加成功"})


@music_bp.route('/playlist/remove_music', methods=['POST'])
def remove_music_from_playlist():
    """从播放列表移除音乐"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"code": 0, "msg": "请登录"})

    data = request.get_json()
    playlist_id = data.get('playlist_id')
    music_id = data.get('music_id')

    if not playlist_id or not music_id:
        return jsonify({"code": 0, "msg": "参数错误"})

    pl = Playlist.query.filter_by(id=playlist_id, user_id=user_id).first()
    if not pl:
        return jsonify({"code": 0, "msg": "播放列表不存在"})

    item = PlaylistItem.query.filter_by(playlist_id=playlist_id, music_id=music_id).first()
    if not item:
        return jsonify({"code": 0, "msg": "音乐不在列表中"})

    db.session.delete(item)
    db.session.commit()

    return jsonify({"code": 1, "msg": "移除成功"})
