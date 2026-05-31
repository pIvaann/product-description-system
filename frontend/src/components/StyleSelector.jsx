import React from 'react';

function StyleSelector({ selected, onChange }) {
    const styles = [
        { id: 'marketing', name: 'Маркетинговый', icon: '📢', desc: 'Продающий текст' },
        { id: 'technical', name: 'Технический', icon: '⚙️', desc: 'Характеристики' },
        { id: 'seo', name: 'SEO', icon: '🔍', desc: 'Для поисковиков' },
        { id: 'simple', name: 'Краткий', icon: '📝', desc: 'Коротко и ясно' }
    ];

    return (
        <div className="style-selector">
            <label>Выберите стиль описания:</label>
            <div className="style-buttons">
                {styles.map(style => (
                    <button
                        key={style.id}
                        className={`style-button ${selected === style.id ? 'active' : ''}`}
                        onClick={() => onChange(style.id)}
                    >
                        <span className="style-icon">{style.icon}</span>
                        <div className="style-info">
                            <span className="style-name">{style.name}</span>
                            <span className="style-desc">{style.desc}</span>
                        </div>
                    </button>
                ))}
            </div>
        </div>
    );
}

export default StyleSelector;