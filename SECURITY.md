# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in this project, please report it responsibly:

1. **Do not** open a public GitHub issue for security vulnerabilities
2. Email the maintainers directly or use GitHub's private vulnerability reporting feature
3. Include a detailed description of the vulnerability and steps to reproduce

We will acknowledge receipt within 48 hours and provide a more detailed response within 7 days.

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Security Considerations

This MCP server connects to Pulse APIs using credentials you provide. Please ensure:

- Never commit API keys or tokens to version control
- Use environment variables for sensitive configuration
- Restrict API key permissions to minimum required scope
- Rotate credentials regularly
