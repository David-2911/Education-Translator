# 🌍 AI-Powered Educational Content Translator

A comprehensive web application designed to break down language barriers in education by translating content from English into Nigerian languages (Yoruba, Hausa, and Igbo). Built with Flask backend and modern web technologies, featuring advanced text-to-speech capabilities optimized for Nigerian languages.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🚀 Features

### 📝 Text Translation
- **Real-time Translation**: Instant translation of English text to Yoruba, Hausa, and Igbo
- **Smart Chunking**: Handles large texts by breaking them into manageable chunks
- **Multiple Translation Backends**: Falls back between Google Translate, Simple Translator, and dictionary-based translation
- **Error Recovery**: Robust error handling ensures translation always produces results

### 📄 Document Translation
- **Multi-format Support**: Translate PDF, DOCX, DOC, PPTX, PPT, and TXT files
- **Structure Preservation**: Maintains original document formatting, styles, and layout
- **Intelligent Processing**: Paragraph-by-paragraph translation preserving document hierarchy
- **Batch Processing**: Efficient handling of large documents with progress tracking

### 🔊 Advanced Text-to-Speech (TTS)
- **Multiple TTS Engines**: 
  - Google Text-to-Speech (gTTS)
  - Microsoft Edge TTS with Nigerian voice support
  - Piper TTS for high-quality local synthesis
- **Voice Customization**: Choose between male and female voices
- **Speech Rate Control**: Adjustable speed (slow, medium, fast)
- **Nigerian Language Enhancement**: Custom pronunciation improvements for local languages

### 🎯 Nigerian Language Optimization
- **Pronunciation Dictionaries**: Custom dictionaries for accurate Nigerian language pronunciation
- **Number-to-Word Conversion**: Automatic conversion of numbers to words in Nigerian languages
- **Phoneme-Based Enhancement**: Advanced phonetic analysis for improved speech quality
- **Cultural Context**: Translations consider Nigerian educational and cultural context

## 🏗️ Architecture

### Backend Components
```
backend/
├── app.py                    # Main Flask application and API endpoints
├── translator.py             # Translation engine with multiple backends
├── file_processor.py         # Document processing and format conversion
├── nigerian_tts.py          # Enhanced TTS for Nigerian languages
└── manage_dictionaries.py   # Dictionary management utilities
```

### Frontend Structure
```
static/
├── css/
│   ├── main.css             # Core application styles
│   └── tts-enhancements.css # TTS-specific styling
└── js/
    └── script.js            # Frontend logic and API interactions

templates/
├── index.html               # Main application interface
└── index_new.html          # Alternative interface design
```

### Resources
```
resources/
├── hausa_phrases.json       # Hausa language phrases and pronunciations
├── hausa_pronunciation.json
├── igbo_phrases.json        # Igbo language phrases and pronunciations
├── igbo_pronunciation.json
├── yoruba_phrases.json      # Yoruba language phrases and pronunciations
└── yoruba_pronunciation.json
```

## 🔧 Installation

### Prerequisites
- Python 3.8 or higher
- Node.js (for optional frontend enhancements)
- Git

### Quick Start

1. **Clone the repository**:
```bash
git clone https://github.com/your-username/education_translator.git
cd education_translator
```

2. **Automated Setup** (Recommended):
```bash
# Make scripts executable
chmod +x setup.sh start.sh

# Run setup script
./setup.sh

# Start the application
./start.sh
```

3. **Manual Setup** (Alternative):
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the application
python run.py
```

4. **Access the application**:
   Open your browser and navigate to `http://localhost:5000`

### Docker Setup (Optional)

```bash
# Build Docker image
docker build -t education-translator .

# Run container
docker run -p 5000:5000 education-translator
```

## 🎮 Usage

### Web Interface

#### Text Translation
1. Navigate to the main page
2. Enter English text in the input field
3. Select target language (Yoruba, Hausa, or Igbo)
4. Click "Translate" to get the translation
5. Use "Play Audio" to hear the pronunciation

#### Document Translation
1. Click on "Upload Document" tab
2. Select a file (PDF, DOCX, PPTX, TXT, etc.)
3. Choose target language
4. Click "Translate Document"
5. Download the translated document in the original format

#### Text-to-Speech Options
- **Engine Selection**: Choose between gTTS, Edge TTS, or Piper TTS
- **Voice Gender**: Select male or female voice
- **Speech Rate**: Adjust speed from slow to fast
- **Language-Specific Voices**: Automatic voice selection for Nigerian languages

### API Endpoints

#### Translation API
```http
POST /api/translate
Content-Type: application/json

{
  "text": "Hello, welcome to class",
  "target_language": "yoruba"
}
```

Response:
```json
{
  "original_text": "Hello, welcome to class",
  "translated_text": "Bawo ni, e kaabo si kilasi",
  "target_language": "yoruba",
  "success": true
}
```

#### Text-to-Speech API
```http
POST /api/text-to-speech
Content-Type: application/json

{
  "text": "E kaabo si kilasi",
  "language": "yoruba",
  "voice_gender": "female",
  "speech_rate": "medium",
  "engine": "edge"
}
```

#### File Translation API
```http
POST /api/translate-file
Content-Type: multipart/form-data

file: [uploaded file]
target_language: yoruba
```

#### System Information APIs
```http
GET /api/languages        # Available languages
GET /api/tts-options     # TTS engines and voice options
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# Translation APIs (optional)
GOOGLE_TRANSLATE_API_KEY=your-google-api-key
AZURE_TRANSLATOR_KEY=your-azure-key
AZURE_TRANSLATOR_REGION=your-region

# TTS Configuration
DEFAULT_TTS_ENGINE=edge
DEFAULT_VOICE_GENDER=female
DEFAULT_SPEECH_RATE=medium

# File Upload Limits
MAX_CONTENT_LENGTH=10485760  # 10MB
```

### Customizing Translation Backends

Edit `backend/translator.py` to modify translation preferences:

```python
# Priority order for translation backends
TRANSLATION_BACKENDS = [
    "googletrans",      # Primary: Google Translate
    "translate",        # Secondary: Simple Translator
    "dictionary"        # Fallback: Dictionary-based
]
```

### Adding Custom Pronunciations

Use the dictionary management utility:

```bash
# Add a word to Yoruba dictionary
python backend/manage_dictionaries.py add-word yoruba "education" "eko"

# Add a phrase to Hausa dictionary
python backend/manage_dictionaries.py add-phrase hausa "Good morning class" "Sannu da safe ajami"

# List all entries
python backend/manage_dictionaries.py list-all yoruba
```

## 🧪 Testing

### Run Unit Tests
```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/test_translation.py
python -m pytest tests/test_file_processing.py
python -m pytest tests/test_tts.py
```

### Manual Testing Checklist

#### Text Translation
- [ ] English to Yoruba translation
- [ ] English to Hausa translation  
- [ ] English to Igbo translation
- [ ] Large text handling (>1000 characters)
- [ ] Special characters and punctuation
- [ ] Error handling for invalid inputs

#### Document Translation
- [ ] PDF document translation
- [ ] Word document (DOCX) translation
- [ ] PowerPoint (PPTX) translation
- [ ] Text file translation
- [ ] Large document handling
- [ ] Format preservation verification

#### Text-to-Speech
- [ ] gTTS engine functionality
- [ ] Edge TTS with Nigerian voices
- [ ] Voice gender selection
- [ ] Speech rate adjustment
- [ ] Audio quality for each language

## 🚀 Deployment

### Production Setup

1. **Environment Configuration**:
```bash
export FLASK_ENV=production
export FLASK_DEBUG=False
```

2. **Using Gunicorn**:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

3. **Using uWSGI**:
```bash
uwsgi --http :5000 --module run:app --processes 4 --threads 2
```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

### Cloud Deployment

#### Heroku
```bash
# Install Heroku CLI and login
heroku create your-app-name
git push heroku main
```

#### AWS EC2
```bash
# Install dependencies on EC2 instance
sudo apt update
sudo apt install python3-pip nginx

# Configure nginx as reverse proxy
# Setup systemd service for the application
```

#### Google Cloud Run
```bash
gcloud run deploy --source .
```

## 📊 Performance Optimization

### Translation Performance
- **Caching**: Implement Redis caching for frequent translations
- **Batch Processing**: Group multiple translations for efficiency
- **Connection Pooling**: Optimize API connections to translation services

### File Processing
- **Async Processing**: Use Celery for large document processing
- **Memory Management**: Stream processing for large files
- **Format Optimization**: Compress output documents when possible

### TTS Performance
- **Audio Caching**: Cache generated audio files
- **Streaming**: Stream audio generation for long texts
- **Quality Settings**: Balance quality vs. processing time

## 🐛 Troubleshooting

### Common Issues

#### Translation Errors
```bash
# Check translation backends status
python -c "from backend.translator import SimpleTranslator; t = SimpleTranslator(); print(t.translation_backends)"

# Test individual backends
python backend/translator.py
```

#### TTS Issues
```bash
# Check TTS engines availability
python -c "
try:
    import edge_tts
    print('Edge TTS: Available')
except ImportError:
    print('Edge TTS: Not available')

try:
    from gtts import gTTS
    print('gTTS: Available')
except ImportError:
    print('gTTS: Not available')
"
```

#### File Processing Problems
```bash
# Check document processing dependencies
python -c "
import pypdf, docx, pptx
print('All document processors available')
"
```

### Log Analysis
```bash
# View application logs
tail -f logs/app.log

# Check translation errors
grep "Translation error" logs/app.log

# Monitor TTS issues
grep "TTS error" logs/app.log
```

## 🤝 Contributing

### Development Setup

1. **Fork the repository**
2. **Create feature branch**:
```bash
git checkout -b feature/your-feature-name
```

3. **Install development dependencies**:
```bash
pip install -r requirements-dev.txt
```

4. **Run pre-commit hooks**:
```bash
pre-commit install
```

### Code Standards
- Follow PEP 8 for Python code
- Use Black for code formatting
- Add docstrings for all functions
- Write unit tests for new features
- Update documentation for API changes

### Submission Process
1. Ensure all tests pass
2. Update relevant documentation
3. Submit pull request with clear description
4. Respond to code review feedback

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Nigerian Language Communities** for pronunciation guidance and cultural context
- **Open Source TTS Projects** including eSpeak, Festival, and Piper TTS
- **Translation API Providers** for enabling multilingual capabilities
- **Educational Technology Researchers** for insights into effective language learning tools

## 📞 Support

### Documentation
- [Full API Documentation](docs/api.md)
- [Deployment Guide](docs/deployment.md)
- [Development Guide](docs/development.md)

### Community
- [GitHub Issues](https://github.com/your-username/education_translator/issues)
- [Discussion Forum](https://github.com/your-username/education_translator/discussions)
- [Wiki](https://github.com/your-username/education_translator/wiki)

### Contact
- **Email**: support@educationtranslator.com
- **Twitter**: [@EduTranslator](https://twitter.com/edutranslator)
- **LinkedIn**: [Educational Content Translator](https://linkedin.com/company/education-translator)

---

**Made with ❤️ for Nigerian Education and powered by AI**
