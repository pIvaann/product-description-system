import React, { useState, useEffect } from 'react';
import { getHistory, deleteHistory } from '../services/api';

function History({ onSelectItem }) {
    const [history, setHistory] = useState([]);
    const [filteredHistory, setFilteredHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const [filterStyle, setFilterStyle] = useState('all');
    const [filterProductType, setFilterProductType] = useState('all');
    const [filterDate, setFilterDate] = useState('all');
    const [productTypes, setProductTypes] = useState([]);

    useEffect(() => {
        loadHistory();
    }, []);

    useEffect(() => {
        applyFilters();
    }, [history, filterStyle, filterProductType, filterDate]);

    const loadHistory = async () => {
        setLoading(true);
        try {
            const data = await getHistory();
            setHistory(data || []);

            const types = [...new Set(data.filter(item => item.product_type).map(item => item.product_type))];
            setProductTypes(types);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const applyFilters = () => {
        let filtered = [...history];

        if (filterStyle !== 'all') {
            filtered = filtered.filter(item => item.style === filterStyle);
        }

        if (filterProductType !== 'all') {
            filtered = filtered.filter(item => item.product_type === filterProductType);
        }

        const now = new Date();
        if (filterDate === 'today') {
            filtered = filtered.filter(item => new Date(item.created_at).toDateString() === now.toDateString());
        } else if (filterDate === 'week') {
            const weekAgo = new Date(now.setDate(now.getDate() - 7));
            filtered = filtered.filter(item => new Date(item.created_at) > weekAgo);
        } else if (filterDate === 'month') {
            const monthAgo = new Date(now.setMonth(now.getMonth() - 1));
            filtered = filtered.filter(item => new Date(item.created_at) > monthAgo);
        }

        setFilteredHistory(filtered);
    };

    const clearFilters = () => {
        setFilterStyle('all');
        setFilterProductType('all');
        setFilterDate('all');
    };

    const handleDelete = async (id, e) => {
        e.stopPropagation();
        if (window.confirm('Удалить эту запись из истории?')) {
            try {
                await deleteHistory(id);
                loadHistory();
            } catch (err) {
                console.error('Ошибка удаления:', err);
                alert('Не удалось удалить запись');
            }
        }
    };

    if (loading) return <div className="history-loading">⏳ Загрузка истории...</div>;
    if (error) return <div className="history-error">❌ {error} <button onClick={loadHistory}>Повторить</button></div>;

    return (
        <div className="history-container">
            <h2>📜 История описаний</h2>

            <div className="filters-bar">
                <div className="filter-group">
                    <label>Стиль:</label>
                    <select value={filterStyle} onChange={(e) => setFilterStyle(e.target.value)}>
                        <option value="all">Все</option>
                        <option value="marketing">Маркетинговый</option>
                        <option value="technical">Технический</option>
                        <option value="seo">SEO</option>
                        <option value="simple">Краткий</option>
                    </select>
                </div>

                <div className="filter-group">
                    <label>Тип товара:</label>
                    <select value={filterProductType} onChange={(e) => setFilterProductType(e.target.value)}>
                        <option value="all">Все</option>
                        {productTypes.map(type => (
                            <option key={type} value={type}>{type}</option>
                        ))}
                    </select>
                </div>

                <div className="filter-group">
                    <label>Период:</label>
                    <select value={filterDate} onChange={(e) => setFilterDate(e.target.value)}>
                        <option value="all">За все время</option>
                        <option value="today">Сегодня</option>
                        <option value="week">За неделю</option>
                        <option value="month">За месяц</option>
                    </select>
                </div>

                <button onClick={clearFilters} className="clear-filters">Сбросить</button>
            </div>

            {filteredHistory.length === 0 ? (
                <p>Нет записей по выбранным фильтрам</p>
            ) : (
                <div className="history-list">
                    {filteredHistory.map((item) => (
                        <div key={item.id} className="history-item" onClick={() => onSelectItem(item)}>
                            <div className="history-item-header">
                                <span className="history-date">{new Date(item.created_at).toLocaleString()}</span>
                                <div className="history-actions">
                                    <span className="history-style">{item.style}</span>
                                    {item.product_type && <span className="history-product-type">📦 {item.product_type}</span>}
                                    <button
                                        className="delete-history-btn"
                                        onClick={(e) => handleDelete(item.id, e)}
                                        title="Удалить"
                                    >
                                        🗑️
                                    </button>
                                </div>
                            </div>
                            <div className="history-item-text">{(item.edited_text || item.generated_text || '').substring(0, 100)}...</div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default History;