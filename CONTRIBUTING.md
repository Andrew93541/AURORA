# Contributing to AURORA

Thank you for your interest in contributing to AURORA! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/AURORA.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Commit: `git commit -m "Add your feature"`
7. Push: `git push origin feature/your-feature-name`
8. Create a Pull Request

## Development Setup

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ui
npm install
```

## Code Style

### Python
- Follow PEP 8
- Use type hints
- Add docstrings to functions
- Keep functions focused and small

### TypeScript/React
- Use functional components
- Follow React hooks best practices
- Use TypeScript types
- Keep components small and reusable

## Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd ui
npm test
```

## Pull Request Guidelines

1. **Title**: Clear and descriptive
2. **Description**: Explain what and why
3. **Tests**: Include tests for new features
4. **Documentation**: Update docs if needed
5. **Code Quality**: Follow style guidelines

## Areas for Contribution

### High Priority
- [ ] Add more intent types
- [ ] Improve ML model accuracy
- [ ] Add more automation capabilities
- [ ] Enhance UI/UX
- [ ] Add comprehensive tests

### Medium Priority
- [ ] Performance optimizations
- [ ] Better error handling
- [ ] More documentation
- [ ] Code refactoring

### Low Priority
- [ ] Additional themes
- [ ] Internationalization
- [ ] Plugin system

## Reporting Bugs

Use GitHub Issues with:
- Clear title
- Steps to reproduce
- Expected vs actual behavior
- System information
- Logs if applicable

## Feature Requests

Use GitHub Issues with:
- Clear description
- Use case
- Proposed solution
- Alternatives considered

## Code of Conduct

- Be respectful
- Be constructive
- Be collaborative
- Be patient

## Questions?

Feel free to open an issue for questions or discussions.

---

Thank you for contributing to AURORA!
