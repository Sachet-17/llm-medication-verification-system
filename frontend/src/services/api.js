/**
 * API client for FastAPI and Django backends
 */
import axios from 'axios';

const FASTAPI_BASE_URL = process.env.REACT_APP_FASTAPI_URL || 'http://localhost:8000';
const DJANGO_BASE_URL = process.env.REACT_APP_DJANGO_URL || 'http://localhost:8001';

// FastAPI client
export const fastapiClient = axios.create({
  baseURL: FASTAPI_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Django client
export const djangoClient = axios.create({
  baseURL: DJANGO_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Verify medication from text
 */
export const verifyMedication = async (text, inputType = 'typed', patientId = null) => {
  try {
    const response = await fastapiClient.post('/api/verify', {
      text,
      input_type: inputType,
      patient_id: patientId,
    });
    return response.data;
  } catch (error) {
    console.error('Verification error:', error);
    throw error;
  }
};

/**
 * Upload file for verification
 */
export const verifyUpload = async (file, inputType = 'handwritten', patientId = null) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('input_type', inputType);
    if (patientId) {
      formData.append('patient_id', patientId);
    }

    const response = await fastapiClient.post('/api/verify/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 60000, // 60 second timeout for file processing
    });
    return response.data;
  } catch (error) {
    console.error('Upload verification error:', error);
    // Provide better error messages
    if (error.response) {
      // Server responded with error
      const errorMsg = error.response.data?.detail || error.response.data?.message || error.message;
      throw new Error(errorMsg);
    } else if (error.request) {
      // Request made but no response (network error)
      throw new Error('Network error: Could not connect to server. Make sure FastAPI is running on http://localhost:8000');
    } else {
      // Something else
      throw new Error(error.message || 'Upload failed');
    }
  }
};

/**
 * Reconcile medications
 */
export const reconcileMedications = async (currentMedications, newMedications) => {
  try {
    const response = await fastapiClient.post('/api/reconcile', {
      current_medications: currentMedications,
      new_medications: newMedications,
    });
    return response.data;
  } catch (error) {
    console.error('Reconciliation error:', error);
    throw error;
  }
};

/**
 * Get performance metrics
 */
export const getMetrics = async () => {
  try {
    const response = await fastapiClient.get('/api/metrics');
    return response.data;
  } catch (error) {
    console.error('Metrics error:', error);
    throw error;
  }
};

/**
 * Get verifications from Django
 */
export const getVerifications = async (patientId = null) => {
  try {
    const url = patientId
      ? `/api/verifications/?patient_id=${patientId}`
      : '/api/verifications/';
    const response = await djangoClient.get(url);
    return response.data;
  } catch (error) {
    console.error('Get verifications error:', error);
    throw error;
  }
};

/**
 * Get medications from Django
 */
export const getMedications = async () => {
  try {
    const response = await djangoClient.get('/api/medications/');
    return response.data;
  } catch (error) {
    console.error('Get medications error:', error);
    throw error;
  }
};

