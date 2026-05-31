import React from 'react';

function LoadingSpinner({ stage, progress, message }) {
    const stages = {
        'loading': '📤 Загрузка изображений...',
        'analyzing': '🔍 Анализ фотографий...',
        'extracting': '📊 Извлечение признаков...',
        'generating': '✍️ Генерация описания...',
        'translating': '🌐 Перевод на русский...',
        'default': '⏳ Обработка изображений...'
    };

    const displayMessage = message || stages[stage] || stages['default'];
    const displayProgress = progress || 50;

    return (
        <div className="loading-spinner">
            <div className="spinner"></div>
            <p>{displayMessage}</p>
            <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${displayProgress}%` }}></div>
            </div>
            <small>Это может занять 10-20 секунд</small>
        </div>
    );
}

export default LoadingSpinner;