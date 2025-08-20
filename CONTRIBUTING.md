# Contributing to YouTube Video Maker & Multi-Channel Uploader

Thank you for considering contributing to this project! This guide will help you get started with contributing code, reporting issues, and suggesting improvements.

## 🤝 How to Contribute

### 🐛 Reporting Bugs
1. **Check existing issues** first to avoid duplicates
2. **Use the issue template** when creating bug reports
3. **Include detailed information**:
   - Operating system and version
   - Python version
   - Error messages (remove any personal info)
   - Steps to reproduce the issue
   - Expected vs actual behavior

### 💡 Suggesting Features
1. **Check existing feature requests** to avoid duplicates
2. **Describe the use case** - why would this be helpful?
3. **Provide implementation ideas** if you have them
4. **Consider backwards compatibility**

### 🔧 Contributing Code
1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes** following the coding standards
4. **Test thoroughly** - ensure nothing breaks
5. **Commit with clear messages**
6. **Submit a pull request**

## 📋 Development Setup

### Prerequisites
- Python 3.8 or higher
- Git
- Google API credentials (for testing)

### Local Setup
```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/youtube-video-maker-uploader.git
cd youtube-video-maker-uploader

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest flake8 black
```

## 🎯 Coding Standards

### Python Style
- **Follow PEP 8** style guidelines
- **Use descriptive variable names** - `channel_name` not `cn`
- **Add docstrings** to all functions and classes
- **Comment complex logic** for clarity
- **Maximum line length**: 88 characters (Black formatter)

### Code Organization
- **One feature per file** when possible
- **Separate concerns** - authentication, uploading, UI, etc.
- **Use type hints** for function parameters and returns
- **Handle errors gracefully** with try/except blocks

### Documentation
- **Update README.md** if you change functionality
- **Add inline comments** for complex logic
- **Document new configuration options**
- **Include usage examples** for new features

## 🧪 Testing Guidelines

### Before Submitting
- [ ] **Test with multiple channels** if authentication-related
- [ ] **Test error conditions** - missing files, invalid configs, etc.
- [ ] **Test on clean environment** - fresh virtual environment
- [ ] **Verify .gitignore** - no sensitive files committed
- [ ] **Check backwards compatibility** - existing configs still work

### Test Cases to Consider
- **Authentication flows** for new brand channels
- **File handling** - missing files, permission errors
- **Configuration loading** - malformed JSON, missing keys
- **API errors** - quota exceeded, network issues
- **Cross-platform compatibility** - Windows, macOS, Linux

## 📝 Commit Message Guidelines

### Format
```
type(scope): brief description

Longer explanation if needed, including:
- What was changed and why
- Any breaking changes
- Related issue numbers (#123)
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code formatting (no logic changes)
- `refactor`: Code restructuring (no feature changes)
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples
```
feat(auth): add support for service account authentication

- Allow authentication using service account JSON files
- Useful for server deployments and CI/CD
- Maintains backwards compatibility with OAuth flow

Fixes #45
```

```
fix(upload): handle thumbnail validation errors gracefully

- Check thumbnail dimensions before upload attempt
- Show clear error message for invalid thumbnails
- Prevent upload failure due to thumbnail issues

Closes #67
```

## 🔒 Security Guidelines

### Sensitive Information
- **Never commit API keys** or credentials
- **Use placeholder values** in example configs
- **Test .gitignore rules** before committing
- **Review all changes** for accidental sensitive data

### Code Security
- **Validate all user inputs** - file paths, channel names, etc.
- **Use secure file permissions** for credential files
- **Handle API errors safely** - don't expose internal details
- **Follow OAuth best practices** for authentication

## 📁 Project Structure

### Core Files
- `youtubeupload.py` - Main uploader with multi-channel support
- `MakeTimerVideos.py` - Video creation functionality
- `youtubecategories.py` - YouTube categories reference
- `youtubemychannels.py` - Channel discovery tool

### Configuration Files
- `requirements.txt` - Python dependencies
- `.gitignore` - Git ignore rules (protects sensitive files)
- `README.md` - Main documentation
- `LICENSE` - MIT license

### Generated Files (not in repo)
- `client_secrets.json` - User's API credentials
- `credentials/` - Authentication tokens per channel
- `channels.json` - User's channel configuration
- `upload/` - Videos waiting for upload
- `finished/` - Successfully uploaded videos

## 🎨 UI/UX Guidelines

### Interactive Menu
- **Clear menu options** with numbered choices
- **Helpful descriptions** for each action
- **Error messages** that guide users to solutions
- **Confirmation prompts** for destructive actions

### Error Handling
- **User-friendly messages** - avoid technical jargon
- **Actionable guidance** - tell users what to do next
- **Graceful degradation** - continue working when possible
- **Logging** for debugging (but not sensitive data)

## 🚀 Feature Development Process

### Planning Phase
1. **Discuss in issues** before starting large features
2. **Consider impact** on existing workflows
3. **Plan backwards compatibility** strategy
4. **Design configuration approach** if needed

### Implementation Phase
1. **Start with tests** - think about edge cases
2. **Implement core functionality** first
3. **Add error handling** and validation
4. **Update documentation** as you go

### Review Phase
1. **Self-review** your changes thoroughly
2. **Test with real YouTube channels** (use test uploads)
3. **Check for security issues**
4. **Verify documentation accuracy**

## 📞 Getting Help

### Where to Ask Questions
- **GitHub Issues** - for bugs and feature requests
- **GitHub Discussions** - for general questions and help
- **Code Comments** - for implementation questions

### Response Times
- **Issues**: Usually responded to within 2-3 days
- **Pull Requests**: Reviewed within 1 week
- **Security Issues**: Addressed immediately

## 🏆 Recognition

Contributors will be:
- **Listed in README.md** - significant contributions
- **Mentioned in release notes** - for features and fixes
- **Given collaborator access** - for regular contributors

## 📜 Code of Conduct

### Our Standards
- **Be respectful** and inclusive in all interactions
- **Focus on constructive feedback** in code reviews
- **Help newcomers** learn and contribute
- **Respect different experience levels** and perspectives

### Unacceptable Behavior
- Personal attacks or harassment
- Publishing private information without permission
- Trolling or inflammatory comments
- Any form of discrimination

## 🔄 Development Workflow

### Typical Contribution Flow
1. **Create Issue** - discuss the change
2. **Fork Repository** - make your own copy
3. **Create Branch** - feature/fix-specific branch
4. **Make Changes** - follow coding standards
5. **Test Thoroughly** - multiple scenarios
6. **Commit Changes** - clear commit messages
7. **Push to Fork** - your feature branch
8. **Create Pull Request** - detailed description
9. **Address Feedback** - respond to code review
10. **Merge** - once approved and tested

### Branch Naming
- `feature/channel-groups` - new features
- `fix/auth-token-refresh` - bug fixes
- `docs/api-setup-guide` - documentation
- `refactor/upload-logic` - code improvements

Thank you for contributing to making YouTube automation better for everyone! 🎉