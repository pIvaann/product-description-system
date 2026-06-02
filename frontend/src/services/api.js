const API_BASE_URL = 'http://localhost:8000/api';

const getAuthHeaders = () => {
    const token = localStorage.getItem('token');
    return token ? { 'Authorization': `Bearer ${token}` } : {};
};

export const register = async (email, fullName, password) => {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, full_name: fullName, password }),
    });
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Ошибка регистрации');
    }
    return response.json();
};

export const login = async (email, password) => {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    const response = await fetch(`${API_BASE_URL}/auth/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Ошибка входа');
    }
    return response.json();
};

export const uploadImage = async (files, style) => {
    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
        formData.append('files', files[i]);
    }
    formData.append('style', style);

    const response = await fetch(`${API_BASE_URL}/upload`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: formData,
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Ошибка загрузки');
    }
    return response.json();
};

export const getResult = async (taskId) => {
    const response = await fetch(`${API_BASE_URL}/result/${taskId}`, {
        headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Ошибка получения результата');
    return response.json();
};

export const saveHistory = async (data) => {
    const response = await fetch(`${API_BASE_URL}/history/save`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Ошибка сохранения истории');
    return response.json();
};

export const getHistory = async () => {
    const response = await fetch(`${API_BASE_URL}/history/all`, {
        headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Ошибка получения истории');
    return response.json();
};

export const updateHistory = async (id, data) => {
    const response = await fetch(`${API_BASE_URL}/history/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(data),
    });
    if (!response.ok) {
        const error = await response.text();
        throw new Error(`Ошибка ${response.status}: ${error}`);
    }
    return response.json();
};

export const deleteHistory = async (id) => {
    const response = await fetch(`${API_BASE_URL}/history/${id}`, {
        method: 'DELETE',
        headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Ошибка удаления записи');
    return response.json();
};

export const getSettings = async () => {
    const response = await fetch(`${API_BASE_URL}/settings/`, {
        headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Ошибка получения настроек');
    return response.json();
};

export const updateSettings = async (settings) => {
    const response = await fetch(`${API_BASE_URL}/settings/`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(settings),
    });
    if (!response.ok) throw new Error('Ошибка сохранения настроек');
    return response.json();
};

export const getCurrentUser = async () => {
    const response = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: getAuthHeaders(),
    });
    if (!response.ok) {
        throw new Error('Ошибка получения пользователя');
    }
    return response.json();
};

export const updateProfile = async (data) => {
    const response = await fetch(`${API_BASE_URL}/auth/update-profile`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(data),
    });
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Ошибка обновления профиля');
    }
    return response.json();
};

export const changePassword = async (data) => {
    const response = await fetch(`${API_BASE_URL}/auth/change-password`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(data),
    });
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Ошибка изменения пароля');
    }
    return response.json();
};