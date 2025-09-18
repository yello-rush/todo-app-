#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import time
import logging

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 数据库配置
DB_CONFIG = {
    'host': 'mysql',  # 容器名称
    'user': 'root',
    'password': 'rootpassword',
    'database': 'todoapp',
    'charset': 'utf8mb4'
}

def get_db_connection():
    """获取数据库连接"""
    max_retries = 5
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            logger.info("数据库连接成功")
            return connection
        except mysql.connector.Error as e:
            retry_count += 1
            logger.warning(f"数据库连接失败 (尝试 {retry_count}/{max_retries}): {e}")
            if retry_count < max_retries:
                time.sleep(5)  # 等待5秒后重试
            else:
                logger.error("数据库连接失败，已达到最大重试次数")
                raise

def init_database():
    """初始化数据库表"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # 创建todos表
        create_table_query = """
        CREATE TABLE IF NOT EXISTS todos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            text VARCHAR(255) NOT NULL,
            completed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        
        cursor.execute(create_table_query)
        connection.commit()
        logger.info("数据库表初始化成功")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise

@app.route('/')
def home():
    """首页"""
    return jsonify({
        "message": "Todo API 服务正在运行",
        "version": "1.0.0",
        "endpoints": {
            "GET /api/todos": "获取所有待办事项",
            "POST /api/todos": "创建新的待办事项",
            "PUT /api/todos/<id>/complete": "标记待办事项为完成",
            "DELETE /api/todos/<id>": "删除待办事项"
        }
    })

@app.route('/health')
def health_check():
    """健康检查"""
    try:
        # 测试数据库连接
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        connection.close()
        
        return jsonify({
            "status": "healthy",
            "database": "connected",
            "timestamp": time.time()
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": time.time()
        }), 500

@app.route('/api/todos', methods=['GET'])
def get_todos():
    """获取所有待办事项"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM todos ORDER BY created_at DESC")
        todos = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        logger.info(f"获取到 {len(todos)} 个待办事项")
        return jsonify(todos)
        
    except Exception as e:
        logger.error(f"获取待办事项失败: {e}")
        return jsonify({"error": "获取待办事项失败"}), 500

@app.route('/api/todos', methods=['POST'])
def create_todo():
    """创建新的待办事项"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "缺少必要的参数"}), 400
        
        text = data['text'].strip()
        if not text:
            return jsonify({"error": "待办事项内容不能为空"}), 400
        
        if len(text) > 255:
            return jsonify({"error": "待办事项内容太长"}), 400
        
        connection = get_db_connection()
        cursor = connection.cursor()
        
        insert_query = "INSERT INTO todos (text) VALUES (%s)"
        cursor.execute(insert_query, (text,))
        connection.commit()
        
        todo_id = cursor.lastrowid
        
        cursor.close()
        connection.close()
        
        logger.info(f"创建新待办事项: {text}")
        return jsonify({
            "id": todo_id,
            "text": text,
            "completed": False,
            "message": "创建成功"
        }), 201
        
    except Exception as e:
        logger.error(f"创建待办事项失败: {e}")
        return jsonify({"error": "创建待办事项失败"}), 500

@app.route('/api/todos/<int:todo_id>/complete', methods=['PUT'])
def complete_todo(todo_id):
    """标记待办事项为完成"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # 检查待办事项是否存在
        cursor.execute("SELECT id FROM todos WHERE id = %s", (todo_id,))
        if not cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({"error": "待办事项不存在"}), 404
        
        # 更新为已完成
        update_query = "UPDATE todos SET completed = TRUE WHERE id = %s"
        cursor.execute(update_query, (todo_id,))
        connection.commit()
        
        cursor.close()
        connection.close()
        
        logger.info(f"标记待办事项 {todo_id} 为已完成")
        return jsonify({"message": "标记完成成功"})
        
    except Exception as e:
        logger.error(f"完成待办事项失败: {e}")
        return jsonify({"error": "操作失败"}), 500

@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """删除待办事项"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # 检查待办事项是否存在
        cursor.execute("SELECT id FROM todos WHERE id = %s", (todo_id,))
        if not cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({"error": "待办事项不存在"}), 404
        
        # 删除待办事项
        delete_query = "DELETE FROM todos WHERE id = %s"
        cursor.execute(delete_query, (todo_id,))
        connection.commit()
        
        cursor.close()
        connection.close()
        
        logger.info(f"删除待办事项 {todo_id}")
        return jsonify({"message": "删除成功"})
        
    except Exception as e:
        logger.error(f"删除待办事项失败: {e}")
        return jsonify({"error": "删除失败"}), 500

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "接口不存在"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "服务器内部错误"}), 500

if __name__ == '__main__':
    # 启动时初始化数据库
    logger.info("正在启动Todo API服务...")
    
    # 等待数据库启动
    logger.info("等待数据库启动...")
    time.sleep(10)
    
    try:
        init_database()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        exit(1)
    
    # 启动Flask应用
    logger.info("启动Flask应用...")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
