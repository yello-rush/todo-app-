// API基础URL
const API_URL = 'http://192.168.174.131:5000/api';

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    loadTodos();
    
    // 回车键添加Todo
    document.getElementById('todoInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            addTodo();
        }
    });
});

// 显示消息
function showMessage(text, type = 'success') {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = text;
    messageDiv.className = type;
    messageDiv.style.display = 'block';
    
    // 3秒后自动隐藏
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 3000);
}

// 加载所有Todo
async function loadTodos() {
    try {
        const response = await fetch(`${API_URL}/todos`);
        
        if (!response.ok) {
            throw new Error('无法加载待办事项');
        }
        
        const todos = await response.json();
        displayTodos(todos);
        updateStats(todos);
        
    } catch (error) {
        console.error('加载Todo失败:', error);
        showMessage('加载待办事项失败，请检查后端服务是否启动', 'error');
        document.getElementById('todoList').innerHTML = 
            '<li class="error">❌ 无法连接到服务器</li>';
    }
}

// 显示Todo列表
function displayTodos(todos) {
    const todoList = document.getElementById('todoList');
    
    if (todos.length === 0) {
        todoList.innerHTML = '<li class="loading">🎉 暂无待办事项，真棒！</li>';
        return;
    }
    
    todoList.innerHTML = todos.map(todo => `
        <li class="todo-item ${todo.completed ? 'completed' : ''}">
            <span class="todo-text">${escapeHtml(todo.text)}</span>
            <div class="todo-actions">
                ${!todo.completed ? 
                    `<button class="btn-small btn-complete" onclick="completeTodo(${todo.id})">完成</button>` : 
                    ''
                }
                <button class="btn-small btn-delete" onclick="deleteTodo(${todo.id})">删除</button>
            </div>
        </li>
    `).join('');
}

// 更新统计信息
function updateStats(todos) {
    const total = todos.length;
    const completed = todos.filter(todo => todo.completed).length;
    const pending = total - completed;
    
    document.getElementById('totalCount').textContent = total;
    document.getElementById('completedCount').textContent = completed;
    document.getElementById('pendingCount').textContent = pending;
}

// 添加新的Todo
async function addTodo() {
    const input = document.getElementById('todoInput');
    const text = input.value.trim();
    
    if (!text) {
        showMessage('请输入待办事项内容', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/todos`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) {
            throw new Error('添加失败');
        }
        
        input.value = '';
        showMessage('添加成功！');
        loadTodos(); // 重新加载列表
        
    } catch (error) {
        console.error('添加Todo失败:', error);
        showMessage('添加失败，请重试', 'error');
    }
}

// 完成Todo
async function completeTodo(id) {
    try {
        const response = await fetch(`${API_URL}/todos/${id}/complete`, {
            method: 'PUT'
        });
        
        if (!response.ok) {
            throw new Error('更新失败');
        }
        
        showMessage('任务已完成！');
        loadTodos(); // 重新加载列表
        
    } catch (error) {
        console.error('完成Todo失败:', error);
        showMessage('操作失败，请重试', 'error');
    }
}

// 删除Todo
async function deleteTodo(id) {
    if (!confirm('确定要删除这个待办事项吗？')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/todos/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            throw new Error('删除失败');
        }
        
        showMessage('删除成功！');
        loadTodos(); // 重新加载列表
        
    } catch (error) {
        console.error('删除Todo失败:', error);
        showMessage('删除失败，请重试', 'error');
    }
}

// 防止XSS攻击的HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
