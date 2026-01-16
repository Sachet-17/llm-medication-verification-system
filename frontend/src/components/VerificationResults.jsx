import React from 'react';

const VerificationResults = ({ result }) => {
  if (!result) return null;

  const { medications, extracted_text, processing_time, request_id } = result;

  return (
    <div className="verification-results">
      <h2>Verification Results</h2>
      <div className="result-meta">
        <p>Request ID: {request_id}</p>
        <p>Processing Time: {processing_time.toFixed(2)}s</p>
        <p>Medications Found: {medications?.length || 0}</p>
      </div>

      {extracted_text && (
        <div className="extracted-text">
          <h3>Extracted Text:</h3>
          <p>{extracted_text}</p>
        </div>
      )}

      {medications && medications.length > 0 && (
        <div className="medications-list">
          <h3>Medications:</h3>
          {medications.map((med, index) => (
            <div key={index} className="medication-card">
              <h4>{med.name}</h4>
              <div className="medication-details">
                {med.dosage && <p><strong>Dosage:</strong> {med.dosage}</p>}
                {med.frequency && <p><strong>Frequency:</strong> {med.frequency}</p>}
                {med.route && <p><strong>Route:</strong> {med.route}</p>}
                {med.duration && <p><strong>Duration:</strong> {med.duration}</p>}
                {med.instructions && <p><strong>Instructions:</strong> {med.instructions}</p>}
                {med.confidence_score && (
                  <p><strong>Confidence:</strong> {(med.confidence_score * 100).toFixed(1)}%</p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {(!medications || medications.length === 0) && (
        <p className="no-results">No medications found in the input.</p>
      )}
    </div>
  );
};

export default VerificationResults;

