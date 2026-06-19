// Global App State
let currentFilter = 'all';
let currentTheme = 'dark';

// DOM Elements
const tasksListContainer = document.getElementById('tasks-list');
const totalCountVal = document.getElementById('total-count-val');
const activeCountVal = document.getElementById('active-count-val');
const completionRateVal = document.getElementById('completion-rate-val');
const progressBarFill = document.getElementById('progress-bar-fill');
const createModalEl = document.getElementById('create-modal');
const taskForm = document.getElementById('task-form');
const quickAddForm = document.getElementById('quick-add-form');

// API Configuration
const API_BASE_URL = '/api/v1/tasks';

// ==========================================
// 1. Initialisation
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
    // Theme setup
    const savedTheme = localStorage.getItem('theme') || 'dark';
    setTheme(savedTheme);

    // Initial load
    loadTasks();
    updateStats();
});

// ==========================================
// 2. Theme Management
// ==========================================
function setTheme(theme) {
    currentTheme = theme;
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);

    // Update active button state
    document.querySelectorAll('.theme-btn').forEach(btn => btn.classList.remove('active'));
    
    if (theme === 'light') {
        document.getElementById('theme-btn-light').classList.add('active');
    } else if (theme === 'dark') {
        document.getElementById('theme-btn-dark').classList.add('active');
    }
}

// ==========================================
// 3. API Requests & CRUD Actions
// ==========================================
async function loadTasks() {
    tasksListContainer.innerHTML = `
        <div class="loading-state">
            <i class="fa-solid fa-circle-notch fa-spin"></i>
            <p>Loading tasks...</p>
        </div>
    `;

    const sortBy = document.getElementById('task-sort').value;
    let url = `${API_BASE_URL}/?skip=0&limit=100`;
    
    if (sortBy === 'due_date') {
        url += `&sort_by=due_date`;
    }

    try {
        const response = await fetch(url);
        
        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.detail || `HTTP Error ${response.status}`);
        }

        const tasks = await response.json();
        renderTasks(tasks);
    } catch (error) {
        showToast('Error Loading Tasks', error.message, 'error');
        tasksListContainer.innerHTML = `
            <div class="empty-state">
                <i class="fa-solid fa-triangle-exclamation" style="color: var(--danger);"></i>
                <p>Failed to load tasks</p>
                <span style="font-size:12px;color:var(--text-secondary)">${error.message}</span>
            </div>
        `;
    }
}

async function updateStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        if (!response.ok) {
            throw new Error('Stats endpoint failed');
        }
        
        const stats = await response.json();
        
        totalCountVal.textContent = stats.total_count;
        activeCountVal.textContent = stats.total_count - stats.completed_count;
        completionRateVal.textContent = `${stats.completion_rate}%`;
        
        progressBarFill.style.width = `${stats.completion_rate}%`;
        
    } catch (error) {
        // Reset stats to empty/default on error (e.g. Bug 4 empty database)
        totalCountVal.textContent = '-';
        activeCountVal.textContent = '-';
        completionRateVal.textContent = '-';
        progressBarFill.style.width = '0%';
    }
}

function renderTasks(tasks) {
    // Apply filters
    let filteredTasks = tasks;
    if (currentFilter === 'active') {
        filteredTasks = tasks.filter(t => !t.is_completed);
    } else if (currentFilter === 'completed') {
        filteredTasks = tasks.filter(t => t.is_completed);
    }

    if (filteredTasks.length === 0) {
        tasksListContainer.innerHTML = `
            <div class="empty-state">
                <i class="fa-solid fa-clipboard-list" style="opacity: 0.3; font-size: 24px;"></i>
                <p>No tasks found.</p>
            </div>
        `;
        return;
    }

    tasksListContainer.innerHTML = '';
    
    filteredTasks.forEach(task => {
        const taskCard = document.createElement('div');
        taskCard.className = `task-card panel ${task.is_completed ? 'completed' : ''}`;
        taskCard.id = `task-row-${task.id}`;

        const priorityClass = `tag-priority-${task.priority}`;
        
        let metaPills = '';
        if (task.metadata && task.metadata.category) {
            metaPills += `<span class="task-tag tag-category"><i class="fa-solid fa-folder"></i> ${task.metadata.category}</span>`;
        }
        
        taskCard.innerHTML = `
            <div class="task-card-left">
                <label class="checkbox-container">
                    <input type="checkbox" ${task.is_completed ? 'checked' : ''} onchange="toggleTaskStatus(${task.id}, this.checked)">
                    <span class="checkmark"></span>
                </label>
                <div class="task-details">
                    <span class="task-title">${escapeHTML(task.title)}</span>
                    ${task.description ? `<span class="task-description">${escapeHTML(task.description)}</span>` : ''}
                    <div class="task-meta-tags">
                        <span class="task-tag ${priorityClass}">${task.priority}</span>
                        ${task.due_date ? `<span class="task-tag tag-due"><i class="fa-regular fa-calendar-days"></i> ${task.due_date}</span>` : ''}
                        ${metaPills}
                    </div>
                </div>
            </div>
            <div class="task-card-right">
                <button class="btn-icon" title="Delete Task" onclick="deleteTask(${task.id})">
                    <i class="fa-solid fa-trash-can"></i>
                </button>
            </div>
        `;
        
        tasksListContainer.appendChild(taskCard);
    });
}

async function toggleTaskStatus(taskId, isCompleted) {
    try {
        const response = await fetch(`${API_BASE_URL}/${taskId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ is_completed: isCompleted })
        });

        if (!response.ok) {
            throw new Error(`Failed to update task status`);
        }

        showToast('Task Updated', `Task status updated.`, 'success');
        loadTasks();
        updateStats();
    } catch (error) {
        showToast('Error', error.message, 'error');
    }
}

async function deleteTask(taskId) {
    try {
        const response = await fetch(`${API_BASE_URL}/${taskId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error(`Failed to delete task`);
        }

        showToast('Task Deleted', 'The task was removed.', 'success');
        loadTasks();
        updateStats();
    } catch (error) {
        showToast('Error deleting task', error.message, 'error');
    }
}

// Inline Quick Add Handler
async function handleQuickAdd(event) {
    event.preventDefault();
    
    const title = document.getElementById('quick-task-title').value.trim();
    const priority = document.getElementById('quick-task-priority').value;
    const due_date = document.getElementById('quick-task-due').value || null;

    if (!title) return;

    const payload = {
        title,
        description: null,
        priority,
        due_date,
        is_completed: false
    };

    try {
        const response = await fetch(API_BASE_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Failed to quick create task');
        }

        showToast('Task Added', 'Task added to your list.', 'success');
        quickAddForm.reset();
        
        loadTasks();
        updateStats();
    } catch (error) {
        showToast('Error', error.message, 'error');
    }
}

// Detailed Add Form Handler
async function handleFormSubmit(event) {
    event.preventDefault();
    
    const title = document.getElementById('task-title').value;
    const description = document.getElementById('task-desc').value;
    const priority = document.getElementById('task-priority').value;
    const due_date = document.getElementById('task-due').value || null;
    const category = document.getElementById('task-category').value.trim();

    const payload = {
        title,
        description: description || null,
        priority,
        due_date,
        is_completed: false
    };

    if (category) {
        payload.metadata = { category };
    }

    try {
        const response = await fetch(API_BASE_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || `Failed to create task`);
        }

        showToast('Task Created', `Task created successfully.`, 'success');
        closeModal();
        loadTasks();
        updateStats();
    } catch (error) {
        showToast('Failed to Create Task', error.message, 'error');
    }
}

// ==========================================
// 4. Modal and Tab Controls
// ==========================================
function openModal() {
    createModalEl.style.display = 'flex';
    document.getElementById('task-title').focus();
}

function closeModal() {
    createModalEl.style.display = 'none';
    taskForm.reset();
}

function setFilter(filter) {
    currentFilter = filter;
    
    document.querySelectorAll('.filter-tab').forEach(tab => tab.classList.remove('active'));
    document.getElementById(`filter-${filter}`).classList.add('active');
    
    loadTasks();
}

// ==========================================
// 5. UI Helpers
// ==========================================
function showToast(title, message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let iconClass = 'fa-circle-info';
    if (type === 'success') iconClass = 'fa-circle-check';
    if (type === 'warning') iconClass = 'fa-triangle-exclamation';
    if (type === 'error') iconClass = 'fa-circle-xmark';

    toast.innerHTML = `
        <i class="fa-solid ${iconClass}"></i>
        <div class="toast-info">
            <span class="toast-title">${escapeHTML(title)}</span>
            <span class="toast-message">${escapeHTML(message)}</span>
        </div>
        <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 300);
        }
    }, 4000);
}

function escapeHTML(str) {
    if (!str) return '';
    return str.replace(/[&<>'"]/g, 
        tag => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            "'": '&#39;',
            '"': '&quot;'
        }[tag] || tag)
    );
}
