import React, { useState, useEffect } from 'react';
import { getHistory } from '../services/api';

function ABTest({ onClose, onUpdate }) {
    const [descriptions, setDescriptions] = useState([]);
    const [selectedForTest, setSelectedForTest] = useState([]);
    const [testResults, setTestResults] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        loadDescriptions();
    }, []);

    const loadDescriptions = async () => {
        setLoading(true);
        try {
            const data = await getHistory();
            setDescriptions(data);
        } catch (err) {
            console.error('Ошибка загрузки:', err);
        } finally {
            setLoading(false);
        }
    };

    const addToTest = (item) => {
        if (!selectedForTest.find(s => s.id === item.id)) {
            setSelectedForTest([...selectedForTest, item]);
            setTestResults(null);
            setError('');
        }
    };

    const removeFromTest = (id) => {
        setSelectedForTest(selectedForTest.filter(s => s.id !== id));
        setTestResults(null);
        setError('');
    };

    const removeAllFromTest = () => {
        setSelectedForTest([]);
        setTestResults(null);
        setError('');
    };

    const runTest = () => {
        if (selectedForTest.length < 2) {
            alert('Добавьте минимум 2 описания для A/B теста');
            return;
        }

        // Проверяем, есть ли у всех выбранных описаний заполненная статистика
        const missingStats = selectedForTest.filter(item => {
            const hasStats = (item.views_count > 0 || item.orders_count > 0 || item.revenue > 0);
            return !hasStats;
        });

        if (missingStats.length > 0) {
            setError(`❌ Статистика не заполнена для ${missingStats.length} описаний. A/B тест невозможен. Заполните статистику через историю генераций.`);
            setTestResults(null);
            return;
        }

        setError('');

        // Рассчитываем результаты на основе реальной статистики
        const results = selectedForTest.map(item => {
            const views = item.views_count || 0;
            const orders = item.orders_count || 0;
            const revenue = item.revenue || 0;

            // Комплексная оценка
            let score = 0;
            if (views > 0) {
                const conversionRate = (orders / views) * 100;
                const avgCheck = orders > 0 ? revenue / orders : 0;
                // Оценка: конверсия (макс 100) + средний чек (макс 50)
                score = conversionRate + (avgCheck / 100);
            } else {
                score = 0;
            }

            return {
                ...item,
                test_score: Math.round(score),
                views: views,
                orders: orders,
                revenue: revenue,
                conversion_rate: views > 0 ? ((orders / views) * 100).toFixed(1) : 0
            };
        });

        // Сортируем по убыванию оценки
        results.sort((a, b) => b.test_score - a.test_score);
        setTestResults(results);
    };

    if (loading) return <div className="abtest-loading">Загрузка...</div>;

    return (
        <div className="abtest-modal">
            <div className="abtest-modal-content">
                <div className="abtest-header">
                    <h3>🧪 A/B тестирование описаний</h3>
                    <button onClick={onClose} className="close-btn">✕</button>
                </div>

                <div className="abtest-body">
                    {error && (
                        <div className="error-message" style={{marginBottom: '1rem', background: '#fed7d7', color: '#9b2c2c', padding: '0.75rem', borderRadius: '8px'}}>
                            {error}
                        </div>
                    )}

                    <div className="descriptions-list">
                        <h4>📋 Доступные описания ({descriptions.length}):</h4>
                        {descriptions.length === 0 ? (
                            <p>Нет сохраненных описаний. Сначала сгенерируйте несколько описаний.</p>
                        ) : (
                            <div className="descriptions-grid" style={{maxHeight: '300px', overflowY: 'auto'}}>
                                {descriptions.map(item => {
                                    const hasStats = (item.views_count > 0 || item.orders_count > 0 || item.revenue > 0);
                                    return (
                                        <div key={item.id} className="abtest-item" style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem', borderBottom: '1px solid #e2e8f0'}}>
                                            <div className="abtest-item-text" style={{flex: 1, fontSize: '0.85rem'}}>
                                                {(item.edited_text || item.generated_text).substring(0, 100)}...
                                            </div>
                                            <div className="abtest-item-stats" style={{display: 'flex', gap: '0.5rem', marginRight: '0.5rem'}}>
                                                {hasStats ? (
                                                    <span style={{fontSize: '0.7rem', background: '#c6f6d5', padding: '2px 6px', borderRadius: '12px'}}>📊 есть данные</span>
                                                ) : (
                                                    <span style={{fontSize: '0.7rem', background: '#fed7d7', padding: '2px 6px', borderRadius: '12px'}}>⚠️ нет статистики</span>
                                                )}
                                            </div>
                                            <button
                                                onClick={() => addToTest(item)}
                                                disabled={selectedForTest.find(s => s.id === item.id)}
                                                className="add-to-test-btn"
                                                style={{padding: '0.25rem 0.75rem', background: '#667eea', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer'}}
                                            >
                                                {selectedForTest.find(s => s.id === item.id) ? '✓ Добавлено' : '➕ Добавить'}
                                            </button>
                                        </div>
                                    );
                                })}
                            </div>
                        )}
                    </div>

                    <div className="selected-list" style={{marginTop: '1.5rem'}}>
                        <div className="selected-header" style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem'}}>
                            <h4>🎯 Выбрано для теста ({selectedForTest.length} описаний)</h4>
                            {selectedForTest.length > 0 && (
                                <button onClick={removeAllFromTest} className="clear-all-btn" style={{padding: '0.25rem 0.75rem', background: '#e53e3e', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer'}}>
                                    🗑️ Очистить все
                                </button>
                            )}
                        </div>
                        {selectedForTest.length === 0 && (
                            <p className="empty-selected" style={{color: '#a0aec0', fontStyle: 'italic', padding: '0.5rem', textAlign: 'center'}}>
                                Добавьте 2 и более описания со статистикой для A/B теста
                            </p>
                        )}
                        {selectedForTest.map(item => (
                            <div key={item.id} className="selected-item" style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem', background: '#f7fafc', margin: '0.25rem 0', borderRadius: '8px'}}>
                                <div className="selected-item-text" style={{flex: 1, fontSize: '0.8rem'}}>
                                    {(item.edited_text || item.generated_text).substring(0, 80)}...
                                </div>
                                <div className="selected-item-stats" style={{display: 'flex', gap: '0.5rem', marginRight: '0.5rem', fontSize: '0.7rem'}}>
                                    {item.views_count > 0 && <span>👁️ {item.views_count}</span>}
                                    {item.orders_count > 0 && <span>🛒 {item.orders_count}</span>}
                                    {item.revenue > 0 && <span>💰 {(item.revenue).toLocaleString()}₽</span>}
                                </div>
                                <button onClick={() => removeFromTest(item.id)} className="remove-btn" style={{background: 'none', border: 'none', cursor: 'pointer', color: '#e53e3e', fontSize: '1.2rem'}}>✕</button>
                            </div>
                        ))}
                        {selectedForTest.length >= 2 && !testResults && (
                            <button onClick={runTest} className="run-test-btn" style={{width: '100%', padding: '0.5rem', marginTop: '0.5rem', background: '#48bb78', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer'}}>
                                🚀 Запустить A/B тест ({selectedForTest.length} описаний)
                            </button>
                        )}
                    </div>

                    {testResults && (
                        <div className="test-results" style={{marginTop: '1rem', borderTop: '1px solid #e2e8f0', paddingTop: '1rem'}}>
                            <h4>📊 Результаты A/B тестирования:</h4>
                            <div className="results-chart">
                                {testResults.map((item, idx) => (
                                    <div key={item.id} className={`result-item ${idx === 0 ? 'winner' : ''}`} style={{display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.75rem', borderBottom: '1px solid #e2e8f0', ...(idx === 0 ? {background: '#c6f6d5', borderRadius: '8px'} : {})}}>
                                        <div className="result-rank" style={{fontSize: '1.5rem', minWidth: '40px', textAlign: 'center'}}>
                                            {idx === 0 ? '🏆' : `${idx + 1}`}
                                        </div>
                                        <div className="result-text" style={{flex: 1, fontSize: '0.8rem'}}>
                                            {(item.edited_text || item.generated_text).substring(0, 80)}...
                                        </div>
                                        <div className="result-stats" style={{textAlign: 'right', fontSize: '0.7rem'}}>
                                            <div className="result-score">Оценка: {item.test_score}</div>
                                            <div className="result-metrics" style={{display: 'flex', gap: '0.5rem', marginTop: '0.25rem'}}>
                                                <span>👁️ {item.views}</span>
                                                <span>🛒 {item.orders}</span>
                                                <span>📊 {item.conversion_rate}%</span>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                                <div style={{marginTop: '1rem', padding: '0.75rem', background: '#edf2f7', borderRadius: '8px', textAlign: 'center'}}>
                                    <strong>🏆 Победитель:</strong> описание №1 — {testResults[0].test_score} баллов
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default ABTest;