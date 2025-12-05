import React, { useState, useEffect } from 'react';
import BatchCard from './BatchCard';
import ChatWidget from './ChatWidget';
import './Dashboard.css';
import './UserInfo.css';

const Dashboard = ({ user, onLogout }) => {
    const [batches, setBatches] = useState([]);
    const [analyzing, setAnalyzing] = useState(false);
    const [error, setError] = useState(null);
    const [selectedBatch, setSelectedBatch] = useState(null);

    useEffect(() => {
        fetch('http://localhost:5000/api/batches', {
            credentials: 'include'
        })
            .then(res => res.json())
            .then(data => setBatches(data))
            .catch(err => setError("Failed to load batches: " + err.message));
    }, []);

    const runAnalysis = async () => {
        setAnalyzing(true);
        for (let i = 0; i < batches.length; i++) {
            const batch = batches[i];
            setBatches(prev => prev.map(b =>
                b.batch_id === batch.batch_id ? { ...b, status: 'Analyzing...' } : b
            ));

            try {
                const response = await fetch(`http://localhost:5000/api/analyze/${batch.batch_id}`, {
                    method: 'POST',
                    credentials: 'include'
                });
                const result = await response.json();
                setBatches(prev => prev.map(b =>
                    b.batch_id === batch.batch_id ? { ...result, status: 'Analyzed' } : b
                ));
            } catch (err) {
                console.error(`Error analyzing ${batch.batch_id}`, err);
                setBatches(prev => prev.map(b =>
                    b.batch_id === batch.batch_id ? { ...b, status: 'Error' } : b
                ));
            }
            await new Promise(r => setTimeout(r, 500));
        }
        setAnalyzing(false);
    };

    const handleCardClick = (batch) => {
        if (batch.status === 'Analyzed') {
            setSelectedBatch(batch);
        }
    };

    const closeModal = () => {
        setSelectedBatch(null);
    };

    return (
        <div className="dashboard">
            <div className="role-badge-container">
                <span className="user-role">{user.role.toUpperCase()}</span>
                <span className="user-name">{user.full_name}</span>
            </div>

            <div className="logout-container">
                <button onClick={onLogout} className="logout-btn">Logout</button>
            </div>

            <div className="header">
                <h1>🛡️ AI Supply Chain Guardian</h1>
                <p>Multi-Agent Decay Prediction & Dynamic Pricing</p>
            </div>

            <button
                onClick={runAnalysis}
                disabled={analyzing || batches.length === 0}
                className={`analyze-btn ${analyzing ? 'analyzing' : ''}`}
            >
                {analyzing ? '🔄 Analyzing Batches...' : '▶️ Start Live Analysis'}
            </button>

            {error && <div className="error">{error}</div>}

            <div className="batch-grid">
                {batches.map((batch) => (
                    <BatchCard
                        key={batch.batch_id}
                        batch={batch}
                        onClick={() => handleCardClick(batch)}
                    />
                ))}
            </div>

            {selectedBatch && (
                <div className="modal-overlay" onClick={closeModal}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <button className="close-btn" onClick={closeModal}>✕</button>

                        <div className="modal-header">
                            <h2>{selectedBatch.batch_id}</h2>
                            <span className="product-badge">{selectedBatch.product_name}</span>
                        </div>

                        <div className="modal-summary">
                            <div className="summary-item">
                                <span className="label">Stage</span>
                                <span className="value">{selectedBatch.stage}</span>
                            </div>
                            <div className="summary-item">
                                <span className="label">RSL</span>
                                <span className="value">{selectedBatch.decay_agent?.predicted_rsl_days?.toFixed(1)}d</span>
                            </div>
                            <div className="summary-item">
                                <span className="label">Action</span>
                                <span className={`value rec-${selectedBatch.decay_agent?.recommendation?.toLowerCase()}`}>
                                    {selectedBatch.decay_agent?.recommendation}
                                </span>
                            </div>
                            <div className="summary-item">
                                <span className="label">Discount</span>
                                <span className="value">{selectedBatch.markdown_agent?.markdown_percentage}%</span>
                            </div>
                        </div>

                        <div className="agent-details">
                            <h3>🤖 AI Agent Analysis</h3>

                            <div className="agent-block">
                                <div className="agent-header">
                                    <h4>📡 Sensor Interpretation Agent</h4>
                                    <span className={`status-badge ${selectedBatch.sensor_agent?.status?.toLowerCase()}`}>
                                        {selectedBatch.sensor_agent?.status}
                                    </span>
                                </div>
                                <p className="reasoning">{selectedBatch.sensor_agent?.human_readable_reason}</p>
                            </div>

                            <div className="agent-block">
                                <div className="agent-header">
                                    <h4>🚚 Transport Risk Agent</h4>
                                    <span className={`status-badge ${selectedBatch.transport_agent?.physical_risk_score > 0.5 ? 'risk' : 'ok'}`}>
                                        {selectedBatch.transport_agent?.physical_risk_score > 0.5 ? 'HIGH' : 'LOW'}
                                    </span>
                                </div>
                                <p className="reasoning">{selectedBatch.transport_agent?.human_readable_reason}</p>
                            </div>

                            {selectedBatch.storage_agent?.human_readable_reason && (
                                <div className="agent-block">
                                    <div className="agent-header">
                                        <h4>📦 Storage Risk Agent</h4>
                                        <span className={`status-badge ${selectedBatch.storage_agent?.storage_risk_score > 0.5 ? 'risk' : 'ok'}`}>
                                            {selectedBatch.storage_agent?.storage_risk_score > 0.5 ? 'HIGH' : 'LOW'}
                                        </span>
                                    </div>
                                    <p className="reasoning">{selectedBatch.storage_agent?.human_readable_reason}</p>
                                </div>
                            )}

                            <div className="agent-block">
                                <div className="agent-header">
                                    <h4>⏱️ Decay Prediction Agent</h4>
                                    <span className={`status-badge rec-${selectedBatch.decay_agent?.recommendation?.toLowerCase()}`}>
                                        {selectedBatch.decay_agent?.recommendation}
                                    </span>
                                </div>
                                <p className="reasoning">{selectedBatch.decay_agent?.human_readable_reason}</p>
                            </div>

                            <div className="agent-block">
                                <div className="agent-header">
                                    <h4>💰 Markdown Optimization Agent</h4>
                                    <span className={`status-badge ${selectedBatch.markdown_agent?.markdown_percentage > 0 ? 'markdown' : 'ok'}`}>
                                        {selectedBatch.markdown_agent?.markdown_percentage}%
                                    </span>
                                </div>
                                <p className="reasoning">{selectedBatch.markdown_agent?.human_readable_reason}</p>
                            </div>
                        </div>
                    </div>
                </div>
            )}
            <ChatWidget />
        </div>
    );
};

export default Dashboard;
