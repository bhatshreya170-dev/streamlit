import React from 'react';

const BatchCard = ({ batch, onClick }) => {
    const getStatusColor = (status) => {
        if (status === 'Analyzed') return '#10b981';
        if (status === 'Analyzing...') return '#3b82f6';
        if (status === 'Error') return '#ef4444';
        return '#6b7280';
    };

    const isAnalyzed = batch.status === 'Analyzed';
    const decayRec = batch.decay_agent?.recommendation || 'Pending';
    const rsl = batch.decay_agent?.predicted_rsl_days?.toFixed(1) || 'N/A';
    const markdown = batch.markdown_agent?.markdown_percentage || 0;

    // Supply chain stages
    const allStages = ['Collection', 'Transport', 'DC', 'Backroom', 'Shelf', 'Sold'];
    const stagesComplete = batch.stages_complete || [];

    return (
        <div
            className="batch-card"
            onClick={onClick}
            style={{
                cursor: isAnalyzed ? 'pointer' : 'default',
                borderColor: getStatusColor(batch.status)
            }}
        >
            {/* Header */}
            <div className="card-header">
                <div className="batch-id">{batch.batch_id}</div>
                <div className="status-badge" style={{ backgroundColor: getStatusColor(batch.status) }}>
                    {batch.status}
                </div>
            </div>

            {/* Product Info */}
            <div className="product-name">{batch.product_name}</div>

            {/* Initial Batch Info - Before Analysis */}
            {!isAnalyzed && (
                <>
                    <div className="batch-info-grid">
                        <div className="info-item">
                            <span className="info-label">📅 Harvested:</span>
                            <span className="info-value">{batch.harvest_time}</span>
                        </div>
                        <div className="info-item">
                            <span className="info-label">⏱️ Age:</span>
                            <span className="info-value">{batch.age_days} days</span>
                        </div>
                        <div className="info-item">
                            <span className="info-label">🌡️ Initial Temp:</span>
                            <span className="info-value">{batch.initial_temp}°C</span>
                        </div>
                        <div className="info-item">
                            <span className="info-label">📦 Shelf Life:</span>
                            <span className="info-value">{batch.shelf_life} days</span>
                        </div>
                    </div>

                    {/* Supply Chain Progress */}
                    <div className="stage-progress">
                        <div className="progress-label">Supply Chain Progress:</div>
                        <div className="stages-row">
                            {allStages.map((stage, idx) => {
                                const isComplete = stagesComplete.includes(stage);
                                const isCurrent = stage === batch.stage;
                                return (
                                    <div
                                        key={stage}
                                        className={`stage-dot ${isComplete ? 'complete' : ''} ${isCurrent ? 'current' : ''}`}
                                        title={stage}
                                    >
                                        {isCurrent && <span className="current-marker">●</span>}
                                    </div>
                                );
                            })}
                        </div>
                        <div className="current-stage-label">Current: <strong>{batch.stage}</strong></div>
                    </div>
                </>
            )}

            {/* Analysis Results - After Analysis */}
            {isAnalyzed && (
                <>
                    <div className="analysis-results">
                        <div className="result-row highlight">
                            <span className="result-label">📊 RSL:</span>
                            <span className="result-value"><strong>{rsl} days</strong></span>
                        </div>
                        <div className="result-row highlight">
                            <span className="result-label">✅ Recommendation:</span>
                            <span className={`result-value rec-${decayRec.toLowerCase()}`}>
                                <strong>{decayRec}</strong>
                            </span>
                        </div>
                        <div className="result-row highlight">
                            <span className="result-label">💰 Markdown:</span>
                            <span className="result-value"><strong>{markdown}%</strong></span>
                        </div>
                    </div>

                    {/* Click Hint */}
                    <div className="click-hint">
                        🔍 Click for AI Agent Analysis
                    </div>
                </>
            )}
        </div>
    );
};

export default BatchCard;
