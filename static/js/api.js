// API utility functions for authenticated requests

const API_BASE_URL = '/api/';

// Function to refresh access token
async function refreshAccessToken() {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
        throw new Error('No refresh token available');
    }

    const response = await fetch(`${API_BASE_URL}auth/refresh/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            refresh: refreshToken
        })
    });

    if (!response.ok) {
        throw new Error('Failed to refresh token');
    }

    const data = await response.json();
    localStorage.setItem('access_token', data.access);
    if (data.refresh) {
        localStorage.setItem('refresh_token', data.refresh);
    }
    return data.access;
}

// Function to make authenticated API calls with automatic token refresh
async function authenticatedFetch(url, options = {}) {
    let token = localStorage.getItem('access_token');
    if (!token) {
        throw new Error('NO_TOKEN');
    }

    const defaultOptions = {
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
            ...options.headers
        },
        ...options
    };

    let response = await fetch(url, defaultOptions);

    if (response.status === 401) {
        // Token expired, try to refresh
        try {
            const newToken = await refreshAccessToken();
            defaultOptions.headers['Authorization'] = `Bearer ${newToken}`;
            response = await fetch(url, defaultOptions);
        } catch (error) {
            throw new Error('REFRESH_FAILED');
        }
    }

    return response;
}

// Export for use in other scripts
window.authenticatedFetch = authenticatedFetch;