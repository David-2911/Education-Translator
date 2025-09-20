# API Documentation

## Overview

The Educational Content Translator provides a RESTful API for translating text and documents, as well as generating text-to-speech audio for Nigerian languages.

## Base URL
```
http://localhost:5000/api
```

## Authentication
Currently, no authentication is required for API access.

## Rate Limiting
- Text translation: 100 requests per minute
- File translation: 10 requests per minute
- TTS generation: 50 requests per minute

## Endpoints

### Translation

#### Translate Text
Translate English text to Nigerian languages.

**Endpoint**: `POST /api/translate`

**Request Body**:
```json
{
  "text": "string (required) - Text to translate",
  "target_language": "string (required) - yoruba|hausa|igbo"
}
```

**Response**:
```json
{
  "original_text": "Hello, welcome to class",
  "translated_text": "Bawo ni, e kaabo si kilasi",
  "target_language": "yoruba",
  "success": true
}
```

**Error Response**:
```json
{
  "error": "Error message",
  "success": false
}
```

#### Translate Document
Translate uploaded document files.

**Endpoint**: `POST /api/translate-file`

**Request**: Multipart form data
- `file`: File to translate (PDF, DOCX, PPTX, TXT)
- `target_language`: Target language (yoruba|hausa|igbo)

**Response**: Binary file download

**Error Response**:
```json
{
  "error": "Error message",
  "success": false
}
```

### Text-to-Speech

#### Generate Speech
Convert text to speech with Nigerian language optimization.

**Endpoint**: `POST /api/text-to-speech`

**Request Body**:
```json
{
  "text": "string (required) - Text to convert to speech",
  "language": "string (required) - yoruba|hausa|igbo|english",
  "voice_gender": "string (optional) - male|female (default: female)",
  "speech_rate": "string (optional) - slow|medium|fast (default: medium)",
  "engine": "string (optional) - gtts|edge|piper (default: edge)"
}
```

**Response**: Binary audio file (MP3)

**Error Response**:
```json
{
  "error": "Error message",
  "success": false
}
```

### System Information

#### Get Supported Languages
List all supported translation languages.

**Endpoint**: `GET /api/languages`

**Response**:
```json
{
  "languages": {
    "yoruba": "Yoruba",
    "hausa": "Hausa", 
    "igbo": "Igbo"
  }
}
```

#### Get TTS Options
Get available TTS engines, voices, and settings.

**Endpoint**: `GET /api/tts-options`

**Response**:
```json
{
  "engines": ["gtts", "edge", "piper"],
  "voices": {
    "yoruba": {
      "female": ["en-NG-EzinneNeural"],
      "male": ["en-NG-AbeoNeural"]
    },
    "hausa": {
      "female": ["en-NG-EzinneNeural"],
      "male": ["en-NG-AbeoNeural"]
    },
    "igbo": {
      "female": ["en-NG-EzinneNeural"],
      "male": ["en-NG-AbeoNeural"]
    }
  },
  "rates": ["slow", "medium", "fast"],
  "recommended": {
    "yoruba": "edge",
    "hausa": "edge",
    "igbo": "edge"
  }
}
```

## Error Codes

| Code | Description |
|------|-------------|
| 400  | Bad Request - Invalid parameters |
| 413  | Payload Too Large - File size exceeds limit |
| 415  | Unsupported Media Type - Invalid file format |
| 429  | Too Many Requests - Rate limit exceeded |
| 500  | Internal Server Error - Translation/processing failed |

## Usage Examples

### Python
```python
import requests

# Text translation
response = requests.post('http://localhost:5000/api/translate', json={
    'text': 'Good morning, students',
    'target_language': 'yoruba'
})
translation = response.json()

# TTS generation
response = requests.post('http://localhost:5000/api/text-to-speech', json={
    'text': translation['translated_text'],
    'language': 'yoruba',
    'voice_gender': 'female',
    'engine': 'edge'
})
with open('output.mp3', 'wb') as f:
    f.write(response.content)
```

### JavaScript
```javascript
// Text translation
const translateText = async (text, targetLanguage) => {
  const response = await fetch('/api/translate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      text: text,
      target_language: targetLanguage
    })
  });
  return await response.json();
};

// File translation
const translateFile = async (file, targetLanguage) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('target_language', targetLanguage);
  
  const response = await fetch('/api/translate-file', {
    method: 'POST',
    body: formData
  });
  return await response.blob();
};
```

### cURL
```bash
# Text translation
curl -X POST http://localhost:5000/api/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello world","target_language":"yoruba"}'

# File translation
curl -X POST http://localhost:5000/api/translate-file \
  -F "file=@document.pdf" \
  -F "target_language=yoruba" \
  --output translated_document.pdf

# TTS generation
curl -X POST http://localhost:5000/api/text-to-speech \
  -H "Content-Type: application/json" \
  -d '{"text":"Bawo ni","language":"yoruba","engine":"edge"}' \
  --output audio.mp3
```

## Best Practices

1. **Text Length**: Keep text under 1000 characters for optimal translation performance
2. **File Size**: Limit file uploads to 10MB for reasonable processing times
3. **Error Handling**: Always check the `success` field in responses
4. **Caching**: Cache translations locally to reduce API calls
5. **Chunking**: For large texts, split into smaller chunks and translate separately

## Limitations

1. **Translation Quality**: Accuracy varies by content complexity and language pair
2. **File Formats**: Limited to PDF, DOCX, PPTX, and TXT files
3. **Voice Quality**: TTS quality depends on the selected engine and language
4. **Processing Time**: Large files may take several minutes to process
5. **Internet Dependency**: Some translation backends require internet connectivity