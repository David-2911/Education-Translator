# Contributing to Educational Content Translator

We welcome contributions to the Educational Content Translator! This document provides guidelines for contributing to the project.

## 🤝 How to Contribute

### Types of Contributions

We welcome several types of contributions:

- **Bug reports and fixes**
- **Feature requests and implementations**
- **Documentation improvements**
- **Translation accuracy improvements**
- **Performance optimizations**
- **Nigerian language pronunciation enhancements**
- **Test coverage improvements**

### Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/education_translator.git
   cd education_translator
   ```
3. **Set up development environment**:
   ```bash
   ./setup.sh
   source venv/bin/activate
   pip install -r requirements-dev.txt
   ```
4. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📝 Development Guidelines

### Code Style

#### Python
- Follow **PEP 8** style guidelines
- Use **Black** for code formatting: `black backend/`
- Use **type hints** where appropriate
- Maximum line length: **88 characters**
- Use descriptive variable and function names

#### JavaScript
- Use **ES6+** features
- Consistent **2-space indentation**
- Use **camelCase** for variables and functions
- Add **JSDoc comments** for functions

#### CSS
- Use **BEM methodology** for class naming
- **Mobile-first** responsive design
- Consistent spacing using **rem/em** units

### Documentation Standards

- **Docstrings** for all Python functions and classes
- **Inline comments** for complex logic
- **README updates** for new features
- **API documentation** for new endpoints

Example Python docstring:
```python
def translate_text(text: str, target_language: str) -> str:
    """
    Translate English text to specified Nigerian language.
    
    Args:
        text: English text to translate
        target_language: Target language code (yoruba, hausa, igbo)
        
    Returns:
        Translated text in target language
        
    Raises:
        ValueError: If target_language is not supported
        TranslationError: If translation service fails
    """
```

### Testing Requirements

#### Unit Tests
- Write tests for **all new functions**
- Achieve **minimum 80% code coverage**
- Use **pytest** framework
- Mock external dependencies

```python
# Example test
def test_yoruba_translation():
    result = translate_text("hello", "yoruba")
    assert result is not None
    assert len(result) > 0
    assert result != "hello"  # Should be translated
```

#### Integration Tests
- Test **API endpoints**
- Test **file processing workflows**
- Test **TTS functionality**

```python
def test_translation_api(client):
    response = client.post('/api/translate', json={
        'text': 'hello',
        'target_language': 'yoruba'
    })
    assert response.status_code == 200
    assert response.json['success'] is True
```

### Commit Message Format

Use **Conventional Commits** format:

```
type(scope): description

[optional body]

[optional footer]
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding/modifying tests
- `chore`: Maintenance tasks

**Examples**:
```
feat(translation): add Igbo number-to-word conversion
fix(tts): resolve Edge TTS timeout for long texts
docs(api): update file translation endpoint documentation
test(translator): add comprehensive translation backend tests
```

## 🐛 Bug Reports

### Before Submitting

1. **Check existing issues** to avoid duplicates
2. **Test with latest version** of the application
3. **Gather relevant information**:
   - Operating system and version
   - Python version
   - Browser (for frontend issues)
   - Input text and target language
   - Error messages and stack traces

### Bug Report Template

```markdown
**Bug Description**
A clear description of the bug.

**Steps to Reproduce**
1. Go to...
2. Enter text...
3. Select language...
4. See error

**Expected Behavior**
What should have happened.

**Actual Behavior**
What actually happened.

**Screenshots**
If applicable, add screenshots.

**Environment**
- OS: [e.g., Ubuntu 20.04]
- Python: [e.g., 3.9.7]
- Browser: [e.g., Chrome 91]

**Additional Context**
Any other relevant information.
```

## ✨ Feature Requests

### Before Submitting

1. **Check existing feature requests**
2. **Consider the scope** - should align with project goals
3. **Think about implementation** complexity

### Feature Request Template

```markdown
**Feature Description**
Clear description of the proposed feature.

**Problem Statement**
What problem does this solve?

**Proposed Solution**
How should this feature work?

**Alternatives Considered**
Other solutions you've considered.

**Nigerian Language Impact**
How does this benefit Nigerian language users?

**Implementation Ideas**
Technical approaches or considerations.
```

## 🌍 Nigerian Language Contributions

We especially welcome contributions that improve support for Nigerian languages:

### Translation Improvements

1. **Dictionary entries**:
   ```bash
   python backend/manage_dictionaries.py add-word yoruba "computer" "kọnputa"
   ```

2. **Phrase translations**:
   ```bash
   python backend/manage_dictionaries.py add-phrase hausa "Good morning, class" "Sannu da safe, ajami"
   ```

3. **Context-specific translations** for educational content

### Pronunciation Enhancements

1. **Phonetic mappings** for better TTS output
2. **Regional dialect variations**
3. **Tone marking improvements**

### Cultural Context

1. **Educational terminology** specific to Nigerian context
2. **Cultural references** in translations
3. **Formal vs. informal language** usage

## 🔧 Technical Contributions

### Backend Contributions

#### Adding Translation Backends

```python
# Example: Adding a new translation service
class NewTranslationBackend:
    def __init__(self, api_key):
        self.api_key = api_key
    
    def translate(self, text, target_language):
        # Implementation
        pass
    
    def is_available(self):
        # Check if service is accessible
        pass
```

#### File Format Support

```python
# Example: Adding support for new file format
def _extract_from_new_format(self, file_path: str) -> Dict[str, Any]:
    """Extract text from new file format"""
    # Implementation
    return {
        "content": extracted_text,
        "type": "new_format",
        "structure": structure_data,
        "metadata": metadata
    }
```

### Frontend Contributions

#### UI/UX Improvements

- **Responsive design** enhancements
- **Accessibility** improvements
- **Performance** optimizations
- **User experience** refinements

#### JavaScript Enhancements

```javascript
// Example: Adding new frontend functionality
class NewFeature {
    constructor(options) {
        this.options = options;
    }
    
    init() {
        // Feature initialization
    }
    
    handleUserAction(event) {
        // Event handling
    }
}
```

## 📋 Pull Request Process

### Before Submitting

1. **Update documentation** if needed
2. **Add/update tests** for your changes
3. **Run the test suite**: `pytest`
4. **Check code style**: `flake8 backend/` and `black backend/`
5. **Test manually** with the development server

### Pull Request Template

```markdown
**Description**
Brief description of changes made.

**Type of Change**
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Nigerian language enhancement

**Testing**
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed

**Checklist**
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests pass locally
- [ ] No breaking changes

**Screenshots** (if applicable)
Add screenshots of UI changes.

**Additional Notes**
Any additional information for reviewers.
```

### Review Process

1. **Automated checks** must pass (tests, linting)
2. **Code review** by maintainer(s)
3. **Testing** in development environment
4. **Documentation review** if applicable
5. **Merge** when approved

## 🎯 Priority Areas

We're particularly interested in contributions in these areas:

### High Priority
- **Translation accuracy** improvements
- **Nigerian language TTS** quality
- **Performance** optimizations
- **Mobile experience** enhancements

### Medium Priority
- **Additional file formats** support
- **Batch translation** features
- **API rate limiting** improvements
- **Error handling** enhancements

### Future Considerations
- **Machine learning** integration
- **Offline mode** support
- **Audio quality** improvements
- **Multi-user** features

## 🏆 Recognition

Contributors are recognized in several ways:

- **CONTRIBUTORS.md** file listing
- **Release notes** mentions
- **Social media** acknowledgments
- **Conference presentations** credits (where applicable)

## 📞 Getting Help

### Community Support

- **GitHub Discussions** for questions and ideas
- **GitHub Issues** for bug reports and feature requests
- **Code review comments** for specific implementation questions

### Maintainer Contact

- Create an issue for technical questions
- Use discussions for broader questions
- Email for sensitive matters: maintainers@educationtranslator.com

## 📜 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of:

- Age, body size, disability, ethnicity
- Gender identity and expression
- Level of experience, education, socio-economic status
- Nationality, personal appearance, race, religion
- Sexual identity and orientation

### Expected Behavior

- **Be respectful** and inclusive
- **Accept constructive criticism** gracefully
- **Focus on community benefit**
- **Show empathy** toward other contributors

### Unacceptable Behavior

- Harassment, trolling, or discriminatory language
- Personal attacks or political arguments
- Public or private harassment
- Publishing private information without permission
- Unprofessional conduct

### Enforcement

Instances of unacceptable behavior may be reported to maintainers. All complaints will be reviewed and investigated promptly and fairly.

## 📄 License

By contributing to this project, you agree that your contributions will be licensed under the same MIT License that covers the project.

---

**Thank you for contributing to Educational Content Translator! 🇳🇬**

Together, we're building technology that breaks down language barriers in Nigerian education.