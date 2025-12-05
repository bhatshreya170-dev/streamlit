import React, { useState } from 'react';
import './Login.css';

const Login = ({ onLoginSuccess }) => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            const response = await fetch('http://localhost:5000/api/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();

            if (response.ok) {
                onLoginSuccess(data.user);
            } else {
                setError(data.error || 'Login failed');
            }
        } catch (err) {
            setError('Connection error. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const quickLogin = (user, pass) => {
        setUsername(user);
        setPassword(pass);
    };

    return (
        <div className="login-container">
            <div className="login-card">
                <div className="login-header">
                    <h1>🛡️ Supply Chain Guardian</h1>
                    <p>AI-Powered Perishable Goods Management</p>
                </div>

                <form onSubmit={handleSubmit} className="login-form">
                    <div className="form-group">
                        <label>Username</label>
                        <input
                            type="text"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            placeholder="Enter username"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label>Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="Enter password"
                            required
                        />
                    </div>

                    {error && <div className="error-message">{error}</div>}

                    <button type="submit" disabled={loading} className="login-btn">
                        {loading ? 'Logging in...' : 'Login'}
                    </button>
                </form>

                <div className="demo-accounts">
                    <p className="demo-title">Demo Accounts:</p>
                    <div className="demo-buttons">
                        <button onClick={() => quickLogin('admin', 'admin123')} className="demo-btn admin">
                            👨‍💼 Admin
                        </button>
                        <button onClick={() => quickLogin('collection_mgr', 'collection123')} className="demo-btn">
                            📦 Collection
                        </button>
                        <button onClick={() => quickLogin('transport_mgr', 'transport123')} className="demo-btn">
                            🚚 Transport
                        </button>
                        <button onClick={() => quickLogin('dc_mgr', 'dc123')} className="demo-btn">
                            🏭 DC
                        </button>
                        <button onClick={() => quickLogin('backroom_mgr', 'backroom123')} className="demo-btn">
                            📥 Backroom
                        </button>
                        <button onClick={() => quickLogin('shelf_mgr', 'shelf123')} className="demo-btn">
                            🛒 Shelf
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Login;
