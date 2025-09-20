# Development Guide

## Getting Started

### Development Environment Setup

1. **Prerequisites**:
   - Python 3.8+ 
   - Git
   - Code editor (VS Code recommended)
   - Node.js (for frontend tooling, optional)

2. **Clone and Setup**:
```bash
git clone <repository-url>
cd education_translator

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Install pre-commit hooks
pre-commit install
```

3. **Environment Configuration**:
```bash
# Create .env file
cp .env.example .env

# Edit with your settings
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key
```

## Project Architecture

### Backend Structure

```
backend/
├── app.py                  # Main Flask application
├── translator.py           # Translation engine
├── file_processor.py       # Document processing
├── nigerian_tts.py        # TTS enhancements
└── manage_dictionaries.py # Dictionary utilities
```

#### Core Components

1. **Flask Application (`app.py`)**:
   - API endpoints
   - Request handling
   - Response formatting
   - Error handling

2. **Translation Engine (`translator.py`)**:
   - Multiple backend support
   - Fallback mechanisms
   - Caching capabilities
   - Error recovery

3. **File Processor (`file_processor.py`)**:
   - Document parsing
   - Format conversion
   - Content extraction
   - Structure preservation

4. **TTS Enhancement (`nigerian_tts.py`)**:
   - Pronunciation improvements
   - Voice selection
   - Audio generation
   - Language-specific optimizations

### Frontend Structure

```
static/
├── css/
│   ├── main.css           # Core styles
│   └── tts-enhancements.css # TTS-specific styles
└── js/
    └── script.js          # Main application logic

templates/
├── index.html             # Main interface
└── index_new.html        # Alternative interface
```

## Development Workflow

### Code Style and Standards

1. **Python Style**:
   - Follow PEP 8
   - Use Black for formatting
   - Maximum line length: 88 characters
   - Use type hints where appropriate

2. **JavaScript Style**:
   - Use ES6+ features
   - Consistent indentation (2 spaces)
   - Descriptive variable names
   - Error handling for async operations

3. **CSS Style**:
   - BEM methodology for class naming
   - Mobile-first responsive design
   - Consistent spacing and typography

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
      - id: black
        language_version: python3

  - repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
      - id: flake8

  - repo: https://github.com/pycqa/isort
    rev: 5.10.1
    hooks:
      - id: isort
        args: ["--profile", "black"]
```

### Testing

#### Unit Tests

```python
# tests/test_translator.py
import pytest
from backend.translator import SimpleTranslator

class TestTranslator:
    def setup_method(self):
        self.translator = SimpleTranslator()
    
    def test_yoruba_translation(self):
        result = self.translator.translate("hello", "yoruba")
        assert result is not None
        assert len(result) > 0
    
    def test_invalid_language(self):
        result = self.translator.translate("hello", "invalid")
        assert "Unsupported language" in result
```

#### Integration Tests

```python
# tests/test_api.py
import pytest
from backend.app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_translate_endpoint(client):
    response = client.post('/api/translate', json={
        'text': 'hello',
        'target_language': 'yoruba'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert 'translated_text' in data
```

#### Test Coverage

```bash
# Run tests with coverage
pip install pytest-cov
pytest --cov=backend tests/

# Generate HTML coverage report
pytest --cov=backend --cov-report=html tests/
```

### Running Development Server

```bash
# Standard Flask development server
python run.py

# With auto-reload for backend changes
export FLASK_ENV=development
export FLASK_DEBUG=True
python run.py

# Alternative: using Flask CLI
export FLASK_APP=run.py
flask run --debug
```

## Adding New Features

### Translation Backends

To add a new translation service:

1. **Create backend class**:
```python
# backend/translators/new_translator.py
class NewTranslator:
    def __init__(self, api_key):
        self.api_key = api_key
    
    def translate(self, text, target_language):
        # Implementation here
        pass
```

2. **Integrate with main translator**:
```python
# backend/translator.py
def _init_translation_backends(self):
    # Add to existing backends
    try:
        from .translators.new_translator import NewTranslator
        self.new_translator = NewTranslator(api_key)
        self.translation_backends.append("new_translator")
    except ImportError:
        self.new_translator = None
```

### TTS Engines

To add a new TTS engine:

1. **Implement engine interface**:
```python
# backend/tts/new_tts.py
class NewTTSEngine:
    def __init__(self):
        self.supported_languages = ['yo', 'ha', 'ig']
    
    def synthesize(self, text, language, voice_options):
        # Implementation here
        return audio_file_path
```

2. **Register in main TTS module**:
```python
# backend/app.py (in text_to_speech function)
elif engine == "new_tts":
    from backend.tts.new_tts import NewTTSEngine
    tts_engine = NewTTSEngine()
    audio_file = tts_engine.synthesize(text, language, voice_options)
```

### File Format Support

To add support for new file formats:

1. **Add format detection**:
```python
# backend/file_processor.py
SUPPORTED_EXTENSIONS = {
    # ... existing formats ...
    ".new_format": "application/new-format",
}
```

2. **Implement extraction method**:
```python
def _extract_from_new_format(self, file_path: str) -> Dict[str, Any]:
    """Extract text from new format file"""
    try:
        # Implementation here
        return {
            "content": extracted_text,
            "type": "new_format",
            "structure": {"sections": sections},
            "metadata": {"original_file": os.path.basename(file_path)},
        }
    except Exception as e:
        logger.error(f"Error extracting from {file_path}: {str(e)}")
        raise
```

3. **Implement creation method**:
```python
def _create_translated_new_format(self, output_path: str, translated_content: Dict[str, Any]) -> Tuple[str, str]:
    """Create translated file in new format"""
    try:
        # Implementation here
        return output_path, SUPPORTED_EXTENSIONS[".new_format"]
    except Exception as e:
        logger.error(f"Error creating {output_path}: {str(e)}")
        # Fallback to text file
        txt_path = output_path.replace(".new_format", ".txt")
        return self._create_translated_txt(txt_path, translated_content["content"])
```

## API Development

### Adding New Endpoints

1. **Define route**:
```python
# backend/app.py
@app.route('/api/new-endpoint', methods=['POST'])
def new_endpoint():
    try:
        data = request.json
        # Validation
        if not data or 'required_field' not in data:
            return jsonify({'error': 'Missing required field'}), 400
        
        # Processing
        result = process_data(data)
        
        return jsonify({
            'result': result,
            'success': True
        })
    except Exception as e:
        logger.error(f"Error in new endpoint: {str(e)}")
        return jsonify({
            'error': str(e),
            'success': False
        }), 500
```

2. **Add input validation**:
```python
from marshmallow import Schema, fields, validate

class NewEndpointSchema(Schema):
    required_field = fields.Str(required=True, validate=validate.Length(min=1))
    optional_field = fields.Int(missing=0, validate=validate.Range(min=0))

@app.route('/api/new-endpoint', methods=['POST'])
def new_endpoint():
    schema = NewEndpointSchema()
    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    # Process validated data
```

3. **Add documentation**:
```python
"""
New Endpoint
---
post:
  summary: Description of endpoint
  parameters:
    - in: body
      schema:
        type: object
        properties:
          required_field:
            type: string
            description: Field description
  responses:
    200:
      description: Success response
    400:
      description: Invalid input
"""
```

## Frontend Development

### JavaScript Architecture

```javascript
// static/js/modules/translator.js
class Translator {
    constructor(apiBase) {
        this.apiBase = apiBase;
    }
    
    async translateText(text, targetLanguage) {
        try {
            const response = await fetch(`${this.apiBase}/translate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: text,
                    target_language: targetLanguage
                })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Translation error:', error);
            throw error;
        }
    }
}

// Usage
const translator = new Translator('/api');
```

### CSS Organization

```css
/* static/css/components/translator.css */
.translator {
    /* Component styles */
}

.translator__input {
    /* Element styles */
}

.translator__input--error {
    /* Modifier styles */
}

/* Responsive design */
@media (max-width: 768px) {
    .translator {
        /* Mobile styles */
    }
}
```

## Debugging

### Backend Debugging

1. **Enable debug mode**:
```python
# run.py
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
```

2. **Add logging**:
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def some_function():
    logger.debug("Debug information")
    logger.info("Processing started")
    logger.warning("Warning message")
    logger.error("Error occurred")
```

3. **Use debugger**:
```python
import pdb

def problematic_function():
    pdb.set_trace()  # Breakpoint
    # Code to debug
```

### Frontend Debugging

1. **Console logging**:
```javascript
console.log('Debug info:', data);
console.warn('Warning:', warning);
console.error('Error:', error);
```

2. **Network debugging**:
```javascript
// Monitor API calls
const originalFetch = window.fetch;
window.fetch = function(...args) {
    console.log('Fetch called:', args);
    return originalFetch.apply(this, args);
};
```

## Performance Optimization

### Backend Optimization

1. **Database queries** (if applicable):
```python
# Use query optimization
from sqlalchemy import select
from sqlalchemy.orm import selectinload

# Eager loading
query = select(Model).options(selectinload(Model.relationship))
```

2. **Caching**:
```python
from functools import lru_cache
from flask_caching import Cache

cache = Cache(app)

@cache.memoize(timeout=300)
def expensive_function(param):
    # Expensive computation
    return result

@lru_cache(maxsize=128)
def translation_cache(text, language):
    return translate_text(text, language)
```

3. **Async processing**:
```python
import asyncio
import aiohttp

async def async_translate(text, language):
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=data) as response:
            return await response.json()
```

### Frontend Optimization

1. **Debouncing**:
```javascript
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const debouncedTranslate = debounce(translateText, 300);
```

2. **Lazy loading**:
```javascript
// Intersection Observer for lazy loading
const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            loadContent(entry.target);
            observer.unobserve(entry.target);
        }
    });
});
```

## Deployment Pipeline

### CI/CD Setup

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
          
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
          
      - name: Run tests
        run: pytest
        
      - name: Run linting
        run: flake8 backend/
        
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Deploy to server
        run: |
          # Deployment commands
```

### Version Management

```bash
# Semantic versioning
git tag v1.0.0
git push origin v1.0.0

# Automatic version bumping
pip install bump2version
bump2version patch  # 1.0.0 -> 1.0.1
bump2version minor  # 1.0.1 -> 1.1.0
bump2version major  # 1.1.0 -> 2.0.0
```

## Contributing Guidelines

### Pull Request Process

1. **Fork and clone** the repository
2. **Create feature branch**: `git checkout -b feature/new-feature`
3. **Make changes** with appropriate tests
4. **Run tests**: `pytest`
5. **Run linting**: `flake8 backend/`
6. **Commit changes**: Use conventional commit messages
7. **Push to fork**: `git push origin feature/new-feature`
8. **Create pull request** with description of changes

### Commit Message Format

```
type(scope): description

body (optional)

footer (optional)
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test additions/modifications
- `chore`: Maintenance tasks

Examples:
```
feat(translator): add support for Igbo language
fix(tts): resolve audio generation timeout issue
docs(api): update translation endpoint documentation
```

### Code Review Checklist

- [ ] Code follows project style guidelines
- [ ] Tests are included for new functionality
- [ ] Documentation is updated
- [ ] No breaking changes (or properly documented)
- [ ] Performance impact is considered
- [ ] Security implications are reviewed
- [ ] Error handling is comprehensive

## Troubleshooting

### Common Development Issues

1. **Module import errors**:
```python
# Ensure proper Python path
import sys
sys.path.append('/path/to/project')
```

2. **Virtual environment issues**:
```bash
# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Port conflicts**:
```bash
# Find process using port
lsof -i :5000
# Kill process
kill -9 <PID>
```

4. **Database connection issues**:
```python
# Check database connectivity
try:
    # Database connection test
    pass
except Exception as e:
    print(f"Database error: {e}")
```

### Performance Issues

1. **Memory leaks**:
```python
# Use memory profiler
pip install memory-profiler
python -m memory_profiler script.py
```

2. **Slow API responses**:
```python
# Add timing middleware
import time
from flask import g

@app.before_request
def before_request():
    g.start_time = time.time()

@app.after_request
def after_request(response):
    diff = time.time() - g.start_time
    if diff > 1.0:  # Log slow requests
        app.logger.warning(f"Slow request: {request.endpoint} took {diff:.2f}s")
    return response
```