import React, { useState, useEffect } from 'react';
import { getSettings, updateSettings } from '../services/api';

function Settings({ onSettingsChange }) {
    const [settings, setSettings] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState('');

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        try {
            const data = await getSettings();
            console.log('Загруженные настройки:', data);
            setSettings(data);
        } catch (err) {
            console.error('Ошибка загрузки настроек:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            console.log('Отправляем настройки:', settings);
            await updateSettings(settings);
            setMessage('✅ Настройки сохранены!');
            if (onSettingsChange) onSettingsChange();
            setTimeout(() => setMessage(''), 3000);
        } catch (err) {
            console.error('Ошибка сохранения:', err);
            setMessage('❌ Ошибка сохранения');
        } finally {
            setSaving(false);
        }
    };

    const generateRandomPrompt = () => {
        const prompts = [
            `✨ {category} в цвете {colors}. {description}\n\n✅ Преимущества:\n• Стильный дизайн\n• Высокое качество\n• {objects}\n\n🔥 Успейте купить!`,
            `{category} {colors} - лучший выбор! {description}\n\nВ комплекте: {objects}\n\n💎 Качество гарантируем\n🚚 Быстрая доставка`,
            `🎯 ХИТ ПРОДАЖ! {category} {colors}\n{description}\n\n📦 В наличии: {objects}\n\n⭐ Отличный подарок!`
        ];
        setSettings({...settings, custom_prompt_template: prompts[Math.floor(Math.random() * prompts.length)]});
    };

    if (loading) return <div className="loading">Загрузка настроек...</div>;

    return (
        <div className="settings-container">
            <h2>⚙️ Настройки генерации</h2>

            <div className="settings-section">
                <h3>📝 Основные настройки</h3>

                <label>Стиль по умолчанию</label>
                <select value={settings.default_style} onChange={(e) => setSettings({...settings, default_style: e.target.value})}>
                    <option value="marketing">📢 Маркетинговый</option>
                    <option value="technical">🔧 Технический</option>
                    <option value="seo">🔍 SEO</option>
                    <option value="simple">📝 Краткий</option>
                </select>

                <label>Длина описания</label>
                <select value={settings.description_length} onChange={(e) => setSettings({...settings, description_length: e.target.value})}>
                    <option value="short">📄 Короткое</option>
                    <option value="medium">📑 Среднее</option>
                    <option value="long">📚 Длинное</option>
                </select>

                <label>Тон описания</label>
                <select value={settings.tone} onChange={(e) => setSettings({...settings, tone: e.target.value})}>
                    <option value="professional">💼 Профессиональный</option>
                    <option value="friendly">😊 Дружелюбный</option>
                    <option value="enthusiastic">🎉 Восторженный</option>
                    <option value="luxury">💎 Премиальный</option>
                </select>
            </div>

            <div className="settings-section">
                <h3>🎨 Оформление</h3>
                <label>
                    <input type="checkbox" checked={settings.use_emojis === 1} onChange={(e) => setSettings({...settings, use_emojis: e.target.checked ? 1 : 0})} />
                    Использовать эмодзи
                </label>
                <label>
                    <input type="checkbox" checked={settings.use_bullet_points === 1} onChange={(e) => setSettings({...settings, use_bullet_points: e.target.checked ? 1 : 0})} />
                    Использовать маркированные списки
                </label>
            </div>

            <div className="settings-section">
                <h3>📋 Что включать в описание</h3>
                <label><input type="checkbox" checked={settings.include_colors === 1} onChange={(e) => setSettings({...settings, include_colors: e.target.checked ? 1 : 0})} /> 🎨 Цвета</label>
                <label><input type="checkbox" checked={settings.include_materials === 1} onChange={(e) => setSettings({...settings, include_materials: e.target.checked ? 1 : 0})} /> 🧵 Материалы</label>
                <label><input type="checkbox" checked={settings.include_benefits === 1} onChange={(e) => setSettings({...settings, include_benefits: e.target.checked ? 1 : 0})} /> 💎 Преимущества</label>
            </div>

            <div className="settings-section">
                <div className="prompt-header">
                    <h3>✏️ Свой шаблон промпта</h3>
                    <button onClick={generateRandomPrompt} className="generate-prompt-btn">🎲 Сгенерировать</button>
                </div>
                <textarea
                    rows={6}
                    placeholder="Ваш шаблон..."
                    value={settings.custom_prompt_template || ''}
                    onChange={(e) => setSettings({...settings, custom_prompt_template: e.target.value})}
                />
                <small>Доступные переменные: {'{category}'}, {'{colors}'}, {'{objects}'}, {'{description}'}</small>
            </div>

            <button onClick={handleSave} disabled={saving} className="save-settings-btn">
                {saving ? '💾 Сохранение...' : '💾 Сохранить настройки'}
            </button>
            {message && <p className="success-message">{message}</p>}
        </div>
    );
}

export default Settings;