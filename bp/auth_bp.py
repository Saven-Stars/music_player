from flask import Blueprint, request, jsonify, session
from model import User
from ex import db

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """注册"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({"code": 0, "msg": "用户名和密码不能为空"})

    if User.query.filter_by(username=username).first():
        return jsonify({"code": 0, "msg": "用户名已存在"})

    user = User(username=username, password=password)
    db.session.add(user)
    db.session.commit()

    return jsonify({"code": 1, "msg": "注册成功", "data": {"id": user.id, "username": user.username}})


@auth_bp.route('/login', methods=['POST'])
def login():
    """登录"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({"code": 0, "msg": "用户名和密码不能为空"})

    user = User.query.filter_by(username=username, password=password).first()
    if not user:
        return jsonify({"code": 0, "msg": "用户名或密码错误"})

    session['user_id'] = user.id
    session['username'] = user.username

    return jsonify({"code": 1, "msg": "登录成功", "data": {"id": user.id, "username": user.username}})


@auth_bp.route('/logout')
def logout():
    """登出"""
    session.clear()
    return jsonify({"code": 1, "msg": "登出成功"})


@auth_bp.route('/info')
def get_user_info():
    """获取当前登录用户信息"""
    user_id = session.get('user_id')

    if not user_id:
        return jsonify({"code": 0, "msg": "未登录"})

    user = User.query.get(user_id)
    if not user:
        return jsonify({"code": 0, "msg": "用户不存在"})

    return jsonify({"code": 1, "data": {"id": user.id, "username": user.username}})
