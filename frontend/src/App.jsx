import React, { useState, useEffect } from 'react';
import ImageUploader from './components/ImageUploader';
import DescriptionCard from './components/DescriptionCard';
import LoadingSpinner from './components/LoadingSpinner';
import Login from './components/Login';
import Register from './components/Register';
import History from './components/History';
import Settings from './components/Settings';
import Profile from './components/Profile';
import ABTest from './components/ABTest';
import { uploadImage, getResult, saveHistory, updateHistory, getSettings, getCurrentUser } from './services/api';
import './styles/App.css';

function App() {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [showLogin, setShowLogin] = useState(true);
    const [activeTab, setActiveTab] = useState('generator');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);
    const [currentHistoryId, setCurrentHistoryId] = useState(null);
    const [lastUploadedFiles, setLastUploadedFiles] = useState(null);
    const [lastUsedStyle, setLastUsedStyle] = useState('marketing');
    const [userSettings, setUserSettings] = useState(null);
    const [currentUser, setCurrentUser] = useState(null);
    const [checkingAuth, setCheckingAuth] = useState(true);

    const [currentStage, setCurrentStage] = useState(null);
    const [currentProgress, setCurrentProgress] = useState(0);
    const [currentMessage, setCurrentMessage] = useState('');

    useEffect(() => {
        const checkAuth = async () => {
            const token = localStorage.getItem('token');
            if (!token) {
                setIsAuthenticated(false);
                setCheckingAuth(false);
                return;
            }
            try {
                const user = await getCurrentUser();
                console.log('Загружен пользователь:', user);
                setCurrentUser(user);
                setIsAuthenticated(true);
                loadUserSettings();
            } catch (err) {
                console.error('Ошибка авторизации:', err);
                localStorage.removeItem('token');
                setIsAuthenticated(false);
            }
            setCheckingAuth(false);
        };
        checkAuth();
    }, []);

    const loadUserSettings = async () => {
        try {
            const settings = await getSettings();
            setUserSettings(settings);
            setLastUsedStyle(settings?.default_style || 'marketing');
        } catch (err) {
            console.error('Ошибка загрузки настроек:', err);
        }
    };

    const handleLogout = () => {
        if (window.confirm('Вы уверены, что хотите выйти из системы?')) {
            localStorage.removeItem('token');
            setIsAuthenticated(false);
            setResult(null);
            setCurrentUser(null);
        }
    };

    const handleUpload = async (files) => {
        setLoading(true);
        setError(null);
        setResult(null);
        setLastUploadedFiles(files);
        setCurrentStage(null);

        try {
            const settings = await getSettings();
            setUserSettings(settings);
            const currentStyle = settings?.default_style || 'marketing';
            setLastUsedStyle(currentStyle);

            const response = await uploadImage(files, currentStyle);
            pollResult(response.task_id);
        } catch (err) {
            setError('Ошибка загрузки: ' + (err.response?.data?.detail || err.message));
            setLoading(false);
        }
    };

    const handleRegenerate = async () => {
        if (!lastUploadedFiles) {
            setError('Нет изображений для повторной генерации');
            return;
        }

        setLoading(true);
        setResult(null);
        setError(null);
        setCurrentStage(null);

        try {
            const settings = await getSettings();
            const currentStyle = settings?.default_style || 'marketing';
            setLastUsedStyle(currentStyle);

            const response = await uploadImage(lastUploadedFiles, currentStyle);
            pollResult(response.task_id);
        } catch (err) {
            setError('Ошибка регенерации: ' + (err.response?.data?.detail || err.message));
            setLoading(false);
        }
    };

    const pollResult = async (id) => {
        let intervalId = null;

        const poll = async () => {
            try {
                const data = await getResult(id);

                if (data.status === 'processing' && data.stage) {
                    setCurrentStage(data.stage);
                    setCurrentProgress(data.progress || 50);
                    setCurrentMessage(data.message);
                    setLoading(true);
                    return;
                }

                if (data.status === 'completed') {
                    setResult(data);
                    setLoading(false);
                    setCurrentStage(null);
                    if (intervalId) clearInterval(intervalId);

                    try {
                        const saveResponse = await saveHistory({
                            generated_text: data.full_description,
                            style: lastUsedStyle,
                            product_type: data.attributes?.product_type,
                            colors: data.attributes?.colors,
                            objects_detected: data.attributes?.objects,
                            base_description: data.attributes?.description
                        });
                        setCurrentHistoryId(saveResponse.id);
                    } catch (err) {
                        console.error('Ошибка сохранения истории:', err);
                    }
                } else if (data.status === 'failed') {
                    setError(data.error || 'Ошибка обработки изображения');
                    setLoading(false);
                    setCurrentStage(null);
                    if (intervalId) clearInterval(intervalId);
                }
            } catch (err) {
                console.error('Polling error:', err);
            }
        };

        await poll();
        intervalId = setInterval(poll, 2000);
    };

    const handleSaveEditedText = async (editedText, historyId) => {
        const id = historyId || currentHistoryId;
        if (id) {
            try {
                await updateHistory(id, { edited_text: editedText });
                setResult({...result, full_description: editedText});
            } catch (err) {
                console.error('Ошибка сохранения:', err);
            }
        }
    };

    const handleUpdateUser = (updatedUser) => {
        console.log('Обновляем пользователя:', updatedUser);
        setCurrentUser(updatedUser);
    };

    if (checkingAuth) {
        return (
            <div className="App">
                <div className="loading-container">
                    <div className="spinner"></div>
                    <p>Проверка авторизации...</p>
                </div>
            </div>
        );
    }

    if (!isAuthenticated) {
        return (
            <div className="App">
                <div className="auth-container">
                    {showLogin ? (
                        <Login onLogin={() => {
                            setIsAuthenticated(true);
                            loadUserSettings();
                        }} />
                    ) : (
                        <Register onRegister={() => setShowLogin(true)} />
                    )}
                    <button className="switch-auth-btn" onClick={() => setShowLogin(!showLogin)}>
                        {showLogin ? 'Нет аккаунта? Зарегистрироваться' : 'Уже есть аккаунт? Войти'}
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="App">
            <header className="header">
                <div className="header-top">
                    <h1>📸 Генератор описаний товаров</h1>
                    <div className="header-buttons">
                        <button onClick={() => setActiveTab('profile')} className="profile-btn">
                            👤 Личный кабинет
                        </button>
                        <button onClick={handleLogout} className="logout-btn">
                            🚪 Выйти
                        </button>
                    </div>
                </div>
                <p>Загрузите фото товара и получите профессиональное описание</p>
            </header>

            <main className="container">
                <div className="tabs">
                    <button className={activeTab === 'generator' ? 'tab-active' : 'tab'} onClick={() => setActiveTab('generator')}>
                        📸 Генератор
                    </button>
                    <button className={activeTab === 'history' ? 'tab-active' : 'tab'} onClick={() => setActiveTab('history')}>
                        📜 История
                    </button>
                    <button className={activeTab === 'settings' ? 'tab-active' : 'tab'} onClick={() => setActiveTab('settings')}>
                        ⚙️ Настройки
                    </button>
                    <button className={activeTab === 'abtest' ? 'tab-active' : 'tab'} onClick={() => setActiveTab('abtest')}>
                        🧪 A/B Тест
                    </button>
                </div>

                {activeTab === 'generator' && (
                    <>
                        <ImageUploader onUpload={handleUpload} disabled={loading} />
                        {loading && (
                            <LoadingSpinner
                                stage={currentStage}
                                progress={currentProgress}
                                message={currentMessage}
                            />
                        )}
                        {error && <div className="error-message">❌ {error}</div>}
                        {result && (
                            <DescriptionCard
                                result={result}
                                onSave={handleSaveEditedText}
                                onRegenerate={handleRegenerate}
                                historyId={currentHistoryId}
                            />
                        )}
                    </>
                )}

                {activeTab === 'profile' && (
                    <Profile
                        user={currentUser}
                        onUpdateUser={handleUpdateUser}
                    />
                )}

                {activeTab === 'history' && (
                    <History
                        onSelectItem={(item) => {
                            setResult({
                                title: item.product_type || item.description || 'Товар',
                                full_description: item.edited_text || item.generated_text,
                                short_description: (item.edited_text || item.generated_text).substring(0, 120),
                                style: item.style,
                                attributes: {
                                    product_type: item.product_type,
                                    colors: item.colors ? JSON.parse(item.colors) : [],
                                    objects: item.objects_detected ? JSON.parse(item.objects_detected) : []
                                }
                            });
                            setCurrentHistoryId(item.id);
                            setActiveTab('generator');
                        }}
                        onUpdate={loadUserSettings}
                    />
                )}

                {activeTab === 'settings' && (
                    <Settings onSettingsChange={loadUserSettings} />
                )}

                {activeTab === 'abtest' && (
                    <ABTest
                        onClose={() => setActiveTab('history')}
                        onUpdate={() => {
                            loadUserSettings();
                            setActiveTab('history');
                        }}
                    />
                )}
            </main>
        </div>
    );
}

export default App;