import React, { useState, useEffect } from 'react';
import { getMetrics } from '../services/api';

const MetricsDashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const data = await getMetrics();
        setMetrics(data);
      } catch (error) {
        console.error('Failed to fetch metrics:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchMetrics();
    const interval = setInterval(fetchMetrics, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  if (loading) return <div>Loading metrics...</div>;
  if (!metrics) return <div>No metrics available</div>;

  return (
    <div className="metrics-dashboard">
      <h2>Performance Metrics</h2>
      <div className="metrics-grid">
        <div className="metric-card">
          <h3>Total Requests</h3>
          <p className="metric-value">{metrics.total_requests || 0}</p>
        </div>
        <div className="metric-card">
          <h3>Average Response Time</h3>
          <p className="metric-value">
            {metrics.average_response_time
              ? `${metrics.average_response_time.toFixed(2)}s`
              : 'N/A'}
          </p>
        </div>
        <div className="metric-card">
          <h3>Success Rate</h3>
          <p className="metric-value">
            {metrics.success_rate
              ? `${(metrics.success_rate * 100).toFixed(1)}%`
              : 'N/A'}
          </p>
        </div>
        <div className="metric-card">
          <h3>Errors</h3>
          <p className="metric-value">{metrics.error_count || 0}</p>
        </div>
      </div>
    </div>
  );
};

export default MetricsDashboard;

