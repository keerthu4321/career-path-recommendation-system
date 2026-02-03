document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');

    // Helper to get form data as JSON
    const getFormData = (form) => {
        const formData = new FormData(form);
        const data = {};
        formData.forEach((value, key) => {
            data[key] = value;
        });
        return data;
    };

    // --- Signup Flow ---
    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = getFormData(registerForm);

            // Validation: Matching passwords
            if (data.password !== data.confirm_password) {
                alert("Passwords do not match!");
                return;
            }

            try {
                console.log("Attempting signup for:", data.username);
                const response = await fetch('/api/auth/register/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data),
                });

                const result = await response.json();

                if (response.status === 201) {
                    console.log("Signup successful!");
                    alert("Account created successfully! Please login.");
                    window.location.href = '/login/';
                } else {
                    console.error("Signup failed:", result);
                    alert("Signup failed: " + JSON.stringify(result));
                }
            } catch (error) {
                console.error("Network error during signup:", error);
                alert("An error occurred. Please try again later.");
            }
        });
    }

    // --- Login Flow ---
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = getFormData(loginForm);

            try {
                console.log("Attempting login for:", data.username);
                const response = await fetch('/api/auth/login/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data),
                });

                const result = await response.json();

                if (response.status === 200) {
                    console.log("Login successful!");
                    // Store tokens
                    localStorage.setItem('access_token', result.access);
                    localStorage.setItem('refresh_token', result.refresh);
                    window.location.href = '/dashboard/';
                } else {
                    console.error("Login failed:", result);
                    alert("Login failed: Invalid credentials.");
                }
            } catch (error) {
                console.error("Network error during login:", error);
                alert("An error occurred. Please try again later.");
            }
        });
    }
});
