const config = {
    apiUrl: process.env.REACT_APP_API_URL || 'http://localhost:8000/api',
    uploadEndpoint: '/upload',
    resultEndpoint: '/result',
    maxFileSize: 10 * 1024 * 1024, // 10 MB
    allowedFormats: ['image/jpeg', 'image/png', 'image/webp'],
    pollingInterval: 2000 // 2 seconds
};

export default config;