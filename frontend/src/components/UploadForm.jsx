import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { verifyUpload, verifyMedication } from '../services/api';

const UploadForm = ({ onVerificationComplete }) => {
  const [file, setFile] = useState(null);
  const [textInput, setTextInput] = useState('');
  const [inputType, setInputType] = useState('handwritten');
  const [patientId, setPatientId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const onDrop = (acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
      setError(null);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg'],
      'application/pdf': ['.pdf'],
      'audio/*': ['.wav', '.mp3', '.m4a'],
    },
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // For typed input, use text instead of file
    if (inputType === 'typed') {
      if (!textInput.trim()) {
        setError('Please enter medication text');
        return;
      }
      
      setLoading(true);
      setError(null);
      
      try {
        const result = await verifyMedication(textInput, inputType, patientId || null);
        onVerificationComplete(result);
      } catch (err) {
        setError(err.response?.data?.detail || err.message || 'Verification failed');
      } finally {
        setLoading(false);
      }
      return;
    }
    
    // For other types, require file upload
    if (!file) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const result = await verifyUpload(file, inputType, patientId || null);
      onVerificationComplete(result);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Verification failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="upload-form">
      <h2>Upload Document or Audio</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Input Type:</label>
          <select
            value={inputType}
            onChange={(e) => setInputType(e.target.value)}
          >
            <option value="handwritten">Handwritten Document</option>
            <option value="pdf">PDF Document</option>
            <option value="typed">Typed Document</option>
            <option value="audio">Audio Recording</option>
          </select>
        </div>

        <div className="form-group">
          <label>Patient ID (optional):</label>
          <input
            type="text"
            value={patientId}
            onChange={(e) => setPatientId(e.target.value)}
            placeholder="Enter patient ID"
          />
        </div>

        {inputType === 'typed' ? (
          <div className="form-group">
            <label>Medication Text:</label>
            <textarea
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder="Paste or type medication information here...&#10;Example: Aspirin 81mg once daily, Metformin 500mg twice daily"
              rows="6"
              style={{ width: '100%', padding: '10px', border: '1px solid #ddd', borderRadius: '5px', fontSize: '16px' }}
            />
          </div>
        ) : (
          <div
            {...getRootProps()}
            className={`dropzone ${isDragActive ? 'active' : ''}`}
          >
            <input {...getInputProps()} />
            {file ? (
              <p>Selected: {file.name}</p>
            ) : (
              <p>Drag & drop a file here, or click to select</p>
            )}
          </div>
        )}

        {error && <div className="error">{error}</div>}

        <button 
          type="submit" 
          disabled={loading || (inputType === 'typed' ? !textInput.trim() : !file)}
        >
          {loading ? 'Processing...' : 'Verify Medications'}
        </button>
      </form>
    </div>
  );
};

export default UploadForm;

