import React, { useState, useEffect } from 'react';
import { updateHistory } from '../services/api';

function DescriptionStats({ historyItem, onClose, onUpdate }) {
    const [stats, setStats] = useState({
        sales_count: 0,
        conversion_rate: 0,
        views_count: 0,
        orders_count: 0,
        revenue: 0
    });
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');
    const [loaded, setLoaded] = useState(false);

    // Загружаем сохраненную статистику при открытии
    useEffect(() => {
        if (historyItem && !loaded) {
            console.log('Загружаем статистику для ID:', historyItem.id);
            console.log('Данные из historyItem:', {
                views_count: historyItem.views_count,
                orders_count: historyItem.orders_count,
                revenue: historyItem.revenue,
                sales_count: historyItem.sales_count,
                conversion_rate: historyItem.conversion_rate
            });

            setStats({
                views_count: historyItem.views_count || 0,
                orders_count: historyItem.orders_count || 0,
                revenue: historyItem.revenue || 0,
                sales_count: historyItem.sales_count || 0,
                conversion_rate: historyItem.conversion_rate || 0
            });
            setLoaded(true);
        }
    }, [historyItem, loaded]);

    const handleSave = async () => {
        setSaving(true);
        setError('');
        setMessage('');

        if (!historyItem?.id) {
            setError('Ошибка: ID описания не найден');
            setSaving(false);
            return;
        }

        // Подготавливаем данные для отправки
        const views = parseInt(stats.views_count) || 0;
        const orders = parseInt(stats.orders_count) || 0;
        const revenue = parseFloat(stats.revenue) || 0;

        // Рассчитываем конверсию
        let conversion = 0;
        if (views > 0) {
            conversion = Math.round((orders / views) * 100);
        }

        const dataToSend = {
            views_count: views,
            orders_count: orders,
            revenue: revenue,
            conversion_rate: conversion,
            sales_count: orders
        };

        console.log('Отправляем данные:', dataToSend);

        try {
            const response = await updateHistory(historyItem.id, dataToSend);
            console.log('Ответ сервера:', response);

            setMessage('✅ Статистика успешно сохранена!');

            // Обновляем локальные данные
            setStats({
                ...stats,
                views_count: views,
                orders_count: orders,
                revenue: revenue,
                conversion_rate: conversion,
                sales_count: orders
            });

            // Обновляем данные в родительском компоненте
            if (onUpdate) {
                await onUpdate();
            }

            setTimeout(() => {
                onClose();
            }, 1500);

        } catch (err) {
            console.error('Ошибка сохранения статистики:', err);
            setError('❌ Ошибка сохранения: ' + (err.response?.data?.detail || err.message || 'Неизвестная ошибка'));
        } finally {
            setSaving(false);
        }
    };

    const calculateConversion = () => {
        const views = parseInt(stats.views_count) || 0;
        const orders = parseInt(stats.orders_count) || 0;
        if (views > 0) {
            const conversion = Math.round((orders / views) * 100);
            setStats({...stats, conversion_rate: conversion});
        } else {
            setError('Сначала введите количество просмотров');
        }
    };

    const conversion = (() => {
        const views = parseInt(stats.views_count) || 0;
        const orders = parseInt(stats.orders_count) || 0;
        return views > 0 ? Math.round((orders / views) * 100) : 0;
    })();

    return (
        <div className="stats-modal">
            <div className="stats-modal-content">
                <div className="stats-header">
                    <h3>📊 Статистика продаж</h3>
                    <button onClick={onClose} className="close-btn">✕</button>
                </div>
                <div className="stats-body">
                    {message && <div className="success-message" style={{marginBottom: '1rem', background: '#c6f6d5', color: '#22543d', padding: '0.5rem', borderRadius: '8px'}}>{message}</div>}
                    {error && <div className="error-message" style={{marginBottom: '1rem', background: '#fed7d7', color: '#9b2c2c', padding: '0.5rem', borderRadius: '8px'}}>{error}</div>}

                    <div className="stats-preview">
                        <p className="stats-preview-text" style={{fontSize: '0.85rem', color: '#4a5568', background: '#f7fafc', padding: '0.75rem', borderRadius: '8px'}}>
                            {(historyItem?.edited_text || historyItem?.generated_text || '').substring(0, 150)}...
                        </p>
                    </div>

                    <div className="stats-item" style={{marginBottom: '1rem'}}>
                        <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>👁️ Количество просмотров:</label>
                        <input
                            type="number"
                            value={stats.views_count}
                            onChange={(e) => setStats({...stats, views_count: parseInt(e.target.value) || 0})}
                            style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                            placeholder="Введите количество просмотров"
                        />
                    </div>

                    <div className="stats-item" style={{marginBottom: '1rem'}}>
                        <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>🛒 Количество заказов:</label>
                        <input
                            type="number"
                            value={stats.orders_count}
                            onChange={(e) => setStats({...stats, orders_count: parseInt(e.target.value) || 0})}
                            style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                            placeholder="Введите количество заказов"
                        />
                    </div>

                    <div className="stats-item" style={{marginBottom: '1rem'}}>
                        <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>💰 Выручка (₽):</label>
                        <input
                            type="number"
                            value={stats.revenue}
                            onChange={(e) => setStats({...stats, revenue: parseFloat(e.target.value) || 0})}
                            style={{width: '100%', padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                            placeholder="Введите выручку"
                        />
                    </div>

                    <div className="stats-item" style={{marginBottom: '1rem'}}>
                        <label style={{display: 'block', fontWeight: 'bold', marginBottom: '0.25rem'}}>📊 Конверсия (%):</label>
                        <div style={{display: 'flex', gap: '0.5rem'}}>
                            <input
                                type="number"
                                value={stats.conversion_rate}
                                onChange={(e) => setStats({...stats, conversion_rate: parseInt(e.target.value) || 0})}
                                style={{flex: 2, padding: '0.5rem', border: '1px solid #e2e8f0', borderRadius: '8px'}}
                                placeholder="Или рассчитать автоматически"
                            />
                            <button
                                className="calc-btn"
                                onClick={calculateConversion}
                                style={{flex: 1, padding: '0.5rem', background: '#667eea', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer'}}
                            >
                                📊 Рассчитать
                            </button>
                        </div>
                    </div>

                    <div className="stats-summary" style={{background: '#edf2f7', padding: '0.75rem', borderRadius: '8px', marginTop: '1rem'}}>
                        <div className="summary-item" style={{display: 'flex', justifyContent: 'space-between', padding: '0.25rem 0'}}>
                            <span className="summary-label" style={{fontWeight: 'bold'}}>Текущая конверсия:</span>
                            <span className="summary-value" style={{fontWeight: 'bold'}}>{conversion}%</span>
                        </div>
                        <div className="summary-item" style={{display: 'flex', justifyContent: 'space-between', padding: '0.25rem 0'}}>
                            <span className="summary-label" style={{fontWeight: 'bold'}}>Средний чек:</span>
                            <span className="summary-value" style={{fontWeight: 'bold'}}>
                                {stats.orders_count > 0 ? (stats.revenue / stats.orders_count).toFixed(2) : 0} ₽
                            </span>
                        </div>
                    </div>
                </div>
                <div className="stats-footer" style={{marginTop: '1.5rem'}}>
                    <button
                        onClick={handleSave}
                        disabled={saving}
                        className="save-stats-btn"
                        style={{width: '100%', padding: '0.75rem', background: '#48bb78', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontSize: '1rem'}}
                    >
                        {saving ? 'Сохранение...' : '💾 Сохранить статистику'}
                    </button>
                </div>
            </div>
        </div>
    );
}

export default DescriptionStats;