import React, { useState, useEffect } from 'react';
import { updateProfile, changePassword, getCurrentUser, login } from '../services/api';

function Profile({ user, onUpdateUser }) {
    const [isEditing, setIsEditing] = useState(false);
    const [editData, setEditData] = useState({
        full_name: '',
        email: ''
    });
    const [passwordData, setPasswordData] = useState({
        old_password: '',
        new_password: '',
        confirm_password: ''
    });
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const [currentUser, setCurrentUser] = useState(user);

    useEffect(() => {
        if (user) {
            setCurrentUser(user);
            setEditData({
                full_name: user.full_name || '',
                email: user.email || ''
            });
        }
    }, [user]);

    const refreshUserData = async () => {
        try {
            const freshUser = await getCurrentUser();
            setCurrentUser(freshUser);
            if (onUpdateUser) {
                onUpdateUser(freshUser);
            }
        } catch (err) {
            console.error('Ошибка обновления данных пользователя:', err);
        }
    };

    const handleUpdateProfile = async () => {
        setLoading(true);
        setError('');
        setMessage('');
        try {
            const updated = await updateProfile(editData);
            setCurrentUser(updated);
            if (onUpdateUser) {
                onUpdateUser(updated);
            }
            setMessage('Профиль успешно обновлен!');
            setIsEditing(false);
            await refreshUserData();
        } catch (err) {
            setError(err.message || 'Ошибка обновления профиля');
        } finally {
            setLoading(false);
        }
    };

    const handleChangePassword = async () => {
        if (passwordData.new_password !== passwordData.confirm_password) {
            setError('Новый пароль и подтверждение не совпадают');
            return;
        }
        if (passwordData.new_password.length < 6) {
            setError('Пароль должен содержать не менее 6 символов');
            return;
        }
        setLoading(true);
        setError('');
        setMessage('');
        try {
            await changePassword({
                old_password: passwordData.old_password,
                new_password: passwordData.new_password
            });
            setMessage('Пароль успешно изменен!');
            setPasswordData({ old_password: '', new_password: '', confirm_password: '' });
        } catch (err) {
            setError(err.message || 'Ошибка изменения пароля');
        } finally {
            setLoading(false);
        }
    };

    if (!currentUser) {
        return <div className="profile-container">Загрузка данных...</div>;
    }

    return (
        <div className="profile-container">
            <h2>👤 Личный кабинет</h2>

            {message && <div className="success-message" style={{background: '#c6f6d5', color: '#22543d', padding: '0.5rem', borderRadius: '8px', marginBottom: '1rem'}}>{message}</div>}
            {error && <div className="error-message" style={{background: '#fed7d7', color: '#9b2c2c', padding: '0.5rem', borderRadius: '8px', marginBottom: '1rem'}}>{error}</div>}

            <div className="profile-section" style={{background: '#f7fafc', borderRadius: '12px', padding: '1.2rem', marginBottom: '1.5rem'}}>
                <h3 style={{marginBottom: '1rem', color: '#2d3748'}}>Личная информация</h3>
                {!isEditing ? (
                    <>
                        <div className="profile-field" style={{marginBottom: '0.75rem', display: 'flex'}}>
                            <label style={{fontWeight: 'bold', width: '120px'}}>Имя:</label>
                            <span>{currentUser.full_name || 'Не указано'}</span>
                        </div>
                        <div className="profile-field" style={{marginBottom: '0.75rem', display: 'flex'}}>
                            <label style={{fontWeight: 'bold', width: '120px'}}>Email:</label>
                            <span>{currentUser.email || ''}</span>
                        </div>
                        <div className="profile-field" style={{marginBottom: '0.75rem', display: 'flex'}}>
                            <label style={{fontWeight: 'bold', width: '120px'}}>Дата регистрации:</label>
                            <span>{currentUser.created_at ? new Date(currentUser.created_at).toLocaleDateString() : 'Не указана'}</span>
                        </div>
                        <button onClick={() => setIsEditing(true)} className="edit-profile-btn" style={{padding: '0.5rem 1rem', background: '#667eea', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer'}}>
                            ✏️ Редактировать профиль
                        </button>
                    </>
                ) : (
                    <>
                        <div className="profile-field" style={{marginBottom: '0.75rem'}}>
                            <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>Имя:</label>
                            <input
                                type="text"
                                value={editData.full_name}
                                onChange={(e) => setEditData({...editData, full_name: e.target.value})}
                                placeholder="Ваше имя"
                                style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                            />
                        </div>
                        <div className="profile-field" style={{marginBottom: '0.75rem'}}>
                            <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>Email:</label>
                            <input
                                type="email"
                                value={editData.email}
                                onChange={(e) => setEditData({...editData, email: e.target.value})}
                                placeholder="Email"
                                style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                            />
                        </div>
                        <div className="profile-buttons" style={{display: 'flex', gap: '0.5rem', marginTop: '1rem'}}>
                            <button onClick={handleUpdateProfile} disabled={loading} className="save-profile-btn" style={{padding: '0.5rem 1rem', background: '#48bb78', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer'}}>
                                {loading ? 'Сохранение...' : '💾 Сохранить'}
                            </button>
                            <button onClick={() => setIsEditing(false)} className="cancel-btn" style={{padding: '0.5rem 1rem', background: '#a0aec0', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer'}}>
                                Отмена
                            </button>
                        </div>
                    </>
                )}
            </div>

            <div className="profile-section" style={{background: '#f7fafc', borderRadius: '12px', padding: '1.2rem', marginBottom: '1.5rem'}}>
                <h3 style={{marginBottom: '1rem', color: '#2d3748'}}>Смена пароля</h3>
                <div className="profile-field" style={{marginBottom: '0.75rem'}}>
                    <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>Текущий пароль:</label>
                    <input
                        type="password"
                        value={passwordData.old_password}
                        onChange={(e) => setPasswordData({...passwordData, old_password: e.target.value})}
                        placeholder="Введите текущий пароль"
                        style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                    />
                </div>
                <div className="profile-field" style={{marginBottom: '0.75rem'}}>
                    <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>Новый пароль:</label>
                    <input
                        type="password"
                        value={passwordData.new_password}
                        onChange={(e) => setPasswordData({...passwordData, new_password: e.target.value})}
                        placeholder="Введите новый пароль (мин. 6 символов)"
                        style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                    />
                </div>
                <div className="profile-field" style={{marginBottom: '0.75rem'}}>
                    <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>Подтверждение:</label>
                    <input
                        type="password"
                        value={passwordData.confirm_password}
                        onChange={(e) => setPasswordData({...passwordData, confirm_password: e.target.value})}
                        placeholder="Подтвердите новый пароль"
                        style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                    />
                </div>
                <button onClick={handleChangePassword} disabled={loading} className="change-password-btn" style={{padding: '0.5rem 1rem', background: '#667eea', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer'}}>
                    {loading ? 'Изменение...' : '🔒 Сменить пароль'}
                </button>
            </div>
        </div>
    );
}

export default Profile;