import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

function ImageUploader({ onUpload, disabled }) {
    const onDrop = useCallback((acceptedFiles) => {
        if (acceptedFiles.length > 0 && !disabled) {
            onUpload(acceptedFiles);
        }
    }, [onUpload, disabled]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'image/*': ['.jpeg', '.jpg', '.png', '.webp']
        },
        maxFiles: 5,
        disabled: disabled,
        multiple: true
    });

    return (
        <div
            {...getRootProps()}
            className={`uploader ${isDragActive ? 'drag-active' : ''} ${disabled ? 'disabled' : ''}`}
        >
            <input {...getInputProps()} />
            <div className="uploader-content">
                <div className="upload-icon">📷</div>
                {isDragActive ? (
                    <p>Отпустите файлы для загрузки...</p>
                ) : (
                    <>
                        <p>Перетащите изображения сюда или нажмите для выбора</p>
                        <small>Можно загрузить до 5 фото (JPEG, PNG, WEBP, макс. 10 МБ)</small>
                    </>
                )}
            </div>
        </div>
    );
}

export default ImageUploader;