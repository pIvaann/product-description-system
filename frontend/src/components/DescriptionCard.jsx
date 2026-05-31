import React, { useState } from 'react';

function DescriptionCard({ result, onSave, onRegenerate }) {
    const [copied, setCopied] = useState(false);
    const [isEditing, setIsEditing] = useState(false);
    const [editedText, setEditedText] = useState(result.full_description);

    const copyToClipboard = () => {
        const text = `${result.title}\n\n${editedText}`;
        navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    const handleSaveEdit = () => {
        onSave && onSave(editedText);
        setIsEditing(false);
    };

    const styleNames = {
        marketing: 'Маркетинговый',
        technical: 'Технический',
        seo: 'SEO',
        simple: 'Краткий'
    };

    // Получаем пути к изображениям
    const imagePaths = result.image_paths || [];
    const baseUrl = 'http://localhost:8000';

    const getImageUrl = (path) => {
        const filename = path.split('\\').pop();
        return `${baseUrl}/uploads/${filename}`;
    };

    return (
        <div className="result-card">
            <div className="result-header">
                <h2>✨ Сгенерированное описание</h2>
                <div className="result-actions">
                    <button onClick={() => onRegenerate && onRegenerate()} className="regenerate-button">
                        🔄 Генерировать повторно
                    </button>
                    <button onClick={() => setIsEditing(!isEditing)} className="edit-button">
                        ✏️ {isEditing ? 'Отмена' : 'Редактировать'}
                    </button>
                    <button onClick={copyToClipboard} className="copy-button">
                        {copied ? '✓ Скопировано!' : '📋 Копировать'}
                    </button>
                </div>
            </div>

            {/* Галерея изображений */}
            {imagePaths.length > 0 && (
                <div className="image-gallery">
                    <h4>📷 Загруженные фото ({imagePaths.length})</h4>
                    <div className="gallery-images">
                        {imagePaths.map((path, idx) => (
                            <img key={idx} src={getImageUrl(path)} alt={`Фото ${idx + 1}`} className="gallery-img" />
                        ))}
                    </div>
                </div>
            )}

            <div className="result-content">
                <div className="product-title">
                    <h3>{result.title}</h3>
                </div>

                <div className="product-full">
                    <h4>📄 Описание:</h4>
                    {isEditing ? (
                        <textarea
                            className="edit-textarea"
                            value={editedText}
                            onChange={(e) => setEditedText(e.target.value)}
                            rows={10}
                        />
                    ) : (
                        <p>{editedText}</p>
                    )}
                </div>

                {isEditing && (
                    <button onClick={handleSaveEdit} className="save-edit-btn">
                        💾 Сохранить изменения
                    </button>
                )}

                <div className="meta-info">
                    <small>Стиль: {styleNames[result.style] || result.style}</small>
                    {result.processing_time && <small>Время: {result.processing_time.toFixed(1)} сек</small>}
                    {result.images_count && <small>📷 Фото: {result.images_count}</small>}
                </div>
            </div>
        </div>
    );
}

export default DescriptionCard;