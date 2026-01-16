import React, { useState } from 'react';
import UploadForm from './components/UploadForm';
import VerificationResults from './components/VerificationResults';
import MetricsDashboard from './components/MetricsDashboard';
import './App.css';

function App() {
  const [verificationResult, setVerificationResult] = useState(null);

  const handleVerificationComplete = (result) => {
    setVerificationResult(result);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>LLM Medication Verification System</h1>
        <p>Multi-modal RAG pipeline for medication verification</p>
      </header>

      <main className="App-main">
        <div className="content-section">
          <UploadForm onVerificationComplete={handleVerificationComplete} />
        </div>

        {verificationResult && (
          <div className="content-section">
            <VerificationResults result={verificationResult} />
          </div>
        )}

        <div className="content-section">
          <MetricsDashboard />
        </div>
      </main>
    </div>
  );
}

export default App;

