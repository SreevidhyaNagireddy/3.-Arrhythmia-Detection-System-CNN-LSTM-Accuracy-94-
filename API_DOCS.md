# API Documentation - Arrhythmia Detection System

## Base URL
```
http://localhost:5000/api
```

---

## Authentication
Currently, the API does not require authentication. For production, add API keys:
```
Authorization: Bearer YOUR_API_KEY
```

---

## Endpoints

### 1. Health Check
Check if the API is running and model is loaded.

**Request:**
```
GET /api/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2024-04-22T10:30:00.123456"
}
```

---

### 2. Get Model Info
Retrieve information about the trained model.

**Request:**
```
GET /api/model-info
```

**Response (200 OK):**
```json
{
  "model_status": "loaded",
  "input_shape": [5000, 12],
  "output_classes": {
    "0": "Normal Sinus Rhythm (N)",
    "1": "Atrial Fibrillation (AF)",
    "2": "Supraventricular Tachycardia (SVT)",
    "3": "Ventricular Tachycardia (VT)",
    "4": "Bradycardia (BR)"
  },
  "num_classes": 5
}
```

---

### 3. Get System Status
Get overall system status.

**Request:**
```
GET /api/status
```

**Response (200 OK):**
```json
{
  "api_status": "running",
  "model_loaded": true,
  "timestamp": "2024-04-22T10:30:00.123456",
  "arrhythmia_classes": {
    "0": "Normal Sinus Rhythm (N)",
    "1": "Atrial Fibrillation (AF)",
    "2": "Supraventricular Tachycardia (SVT)",
    "3": "Ventricular Tachycardia (VT)",
    "4": "Bradycardia (BR)"
  }
}
```

---

### 4. Get Training History
Retrieve training metrics and plots information.

**Request:**
```
GET /api/training-history
```

**Response (200 OK):**
```json
{
  "loss": [0.5, 0.45, 0.40, ...],
  "val_loss": [0.48, 0.44, 0.42, ...],
  "accuracy": [0.80, 0.82, 0.85, ...],
  "val_accuracy": [0.78, 0.81, 0.84, ...],
  "test_loss": 0.38,
  "test_accuracy": 0.92,
  "test_precision": 0.91,
  "test_recall": 0.90,
  "timestamp": "2024-04-22T10:30:00.123456"
}
```

---

### 5. Make Single Prediction

Make an arrhythmia prediction for a single ECG recording.

**Request:**
```
POST /api/predict
Content-Type: application/json
```

**Body:**
```json
{
  "ecg_data": [
    [lead_1_value_1, lead_1_value_2, ..., lead_1_value_5000],
    [lead_2_value_1, lead_2_value_2, ..., lead_2_value_5000],
    ...
    [lead_12_value_1, lead_12_value_2, ..., lead_12_value_5000]
  ]
}
```

**Response (200 OK):**
```json
{
  "predicted_class": 0,
  "predicted_arrhythmia": "Normal Sinus Rhythm (N)",
  "confidence": 0.95,
  "all_predictions": {
    "Normal Sinus Rhythm (N)": 0.95,
    "Atrial Fibrillation (AF)": 0.03,
    "Supraventricular Tachycardia (SVT)": 0.01,
    "Ventricular Tachycardia (VT)": 0.005,
    "Bradycardia (BR)": 0.005
  },
  "timestamp": "2024-04-22T10:30:00.123456"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Expected 12 leads, got 8"
}
```

**Error Response (503 Service Unavailable):**
```json
{
  "error": "Model not loaded"
}
```

---

### 6. Make Batch Predictions

Make predictions for multiple ECG recordings.

**Request:**
```
POST /api/predict-batch
Content-Type: application/json
```

**Body:**
```json
{
  "samples": [
    {
      "ecg_data": [
        [lead_1_values...],
        [lead_2_values...],
        ...,
        [lead_12_values...]
      ]
    },
    {
      "ecg_data": [
        [lead_1_values...],
        [lead_2_values...],
        ...,
        [lead_12_values...]
      ]
    }
  ]
}
```

**Response (200 OK):**
```json
{
  "results": [
    {
      "predicted_class": 0,
      "predicted_arrhythmia": "Normal Sinus Rhythm (N)",
      "confidence": 0.95,
      "all_predictions": {
        "Normal Sinus Rhythm (N)": 0.95,
        "Atrial Fibrillation (AF)": 0.03,
        "Supraventricular Tachycardia (SVT)": 0.01,
        "Ventricular Tachycardia (VT)": 0.005,
        "Bradycardia (BR)": 0.005
      }
    },
    {
      "predicted_class": 1,
      "predicted_arrhythmia": "Atrial Fibrillation (AF)",
      "confidence": 0.87,
      "all_predictions": {
        "Normal Sinus Rhythm (N)": 0.05,
        "Atrial Fibrillation (AF)": 0.87,
        "Supraventricular Tachycardia (SVT)": 0.05,
        "Ventricular Tachycardia (VT)": 0.02,
        "Bradycardia (BR)": 0.01
      }
    }
  ]
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 401 | Unauthorized (invalid API key) |
| 404 | Not Found |
| 429 | Too Many Requests (rate limited) |
| 500 | Internal Server Error |
| 503 | Service Unavailable (model not loaded) |

---

## Data Format Details

### Input Data Shape
- **Total dimensions:** (12 leads, 5000 samples per lead)
- **Data type:** Float32
- **Sampling rate:** Assumed 500 Hz (10 seconds of data)

### ECG Leads (12-lead ECG)
1. Lead I
2. Lead II
3. Lead III
4. Lead aVR
5. Lead aVL
6. Lead aVF
7. Lead V1
8. Lead V2
9. Lead V3
10. Lead V4
11. Lead V5
12. Lead V6

### Value Range
- Typical range: -5 to +5 mV
- Values are automatically normalized by the API

---

## Code Examples

### Python (requests library)

```python
import requests
import json
import numpy as np

API_URL = "http://localhost:5000/api"

# Generate sample ECG data
ecg_data = np.random.randn(12, 5000).tolist()

# Single prediction
response = requests.post(
    f"{API_URL}/predict",
    json={"ecg_data": ecg_data},
    headers={"Content-Type": "application/json"}
)

result = response.json()
print(f"Predicted: {result['predicted_arrhythmia']}")
print(f"Confidence: {result['confidence']:.2%}")

# Batch predictions
samples = [{"ecg_data": np.random.randn(12, 5000).tolist()} for _ in range(3)]
response = requests.post(
    f"{API_URL}/predict-batch",
    json={"samples": samples}
)

results = response.json()
for i, result in enumerate(results['results']):
    print(f"Sample {i+1}: {result['predicted_arrhythmia']} ({result['confidence']:.2%})")
```

### cURL

```bash
# Health check
curl http://localhost:5000/api/health

# Single prediction (using sample data)
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d @sample_request.json

# Get model info
curl http://localhost:5000/api/model-info
```

### JavaScript/jQuery

```javascript
// Single prediction
const ecgData = Array(12).fill(null).map(() => 
  Array(5000).fill(0).map(() => Math.random() - 0.5)
);

fetch('http://localhost:5000/api/predict', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ ecg_data: ecgData })
})
.then(response => response.json())
.then(data => {
  console.log(`Predicted: ${data.predicted_arrhythmia}`);
  console.log(`Confidence: ${(data.confidence * 100).toFixed(1)}%`);
})
.catch(error => console.error('Error:', error));
```

### HTML Form Example

```html
<form id="ecgForm">
  <textarea id="ecgDataInput" placeholder="Paste ECG data (JSON)"></textarea>
  <button type="submit">Analyze</button>
</form>

<script>
document.getElementById('ecgForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  
  const ecgData = JSON.parse(document.getElementById('ecgDataInput').value);
  
  const response = await fetch('http://localhost:5000/api/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ecg_data: ecgData })
  });
  
  const result = await response.json();
  console.log(result);
});
</script>
```

---

## Rate Limiting

Default limits:
- **Production:** 100 requests per minute per IP
- **Development:** No limit

For enterprise deployments, configure custom limits in config.py

---

## Response Times

Typical response times (on modern hardware):
- Health check: < 10ms
- Single prediction: 100-500ms
- Batch prediction (10 samples): 1-5 seconds

---

## Best Practices

1. **Input Validation**
   - Always validate ECG data shape before sending
   - Ensure 12 leads with at least 1000 samples each

2. **Error Handling**
   - Implement retry logic for failed requests
   - Handle rate limits gracefully

3. **Batch Processing**
   - Use batch endpoint for multiple ECGs
   - Reduces overhead for multiple analyses

4. **Data Privacy**
   - Use HTTPS in production
   - Don't log sensitive patient data
   - Implement proper authentication

5. **Monitoring**
   - Track prediction latency
   - Monitor error rates
   - Log all predictions for audit trail

---

## Changelog

### Version 1.0.0 (April 2024)
- Initial release
- All 6 core endpoints
- Batch prediction support
- Training history endpoint

---

For more information, see README.md and DEPLOYMENT.md
