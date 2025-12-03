# Project Constitution - bot.steez LP Tracking Bot

## Core Principles

### 1. Production-Ready Code

- No mock data or placeholder implementations
- All code must be complete and functional
- Error handling at every level
- Comprehensive logging for debugging and monitoring

### 2. Performance & Efficiency

- Prioritize speed and performance above all else
- Async operations for all I/O-bound tasks
- Efficient rate limiting (per-user, not global)
- Caching where appropriate to reduce API calls

### 3. Code Quality Standards

- **NEVER use string concatenation** - use proper formatting methods
- No hardcoded values - use environment variables or config files
- Complete file implementations - no TODOs or placeholders
- Proper error handling with logging

### 4. Security & Reliability

- Environment variables for all sensitive data
- Input validation on all user commands
- Per-user rate limiting to prevent abuse
- Graceful shutdown handling
- No exposed credentials or private keys

### 5. Maintainability

- Clear project structure
- Comprehensive documentation
- Project management file tracking all tasks
- Version control with descriptive commits

### 6. User Experience

- Clear, helpful error messages
- Fast response times
- Informative output formatting
- Rate limit feedback to users

### 7. Blockchain Integration

- Real blockchain data only (no mocks)
- Proper Web3 integration for Velodrome V3
- Support for Optimism network
- Accurate LP balance calculations

### 8. Extensibility

- Modular design for easy expansion
- Support for multiple protocols in future
- Database-ready structure for historical tracking
- API-ready architecture

## Development Workflow

1. Read entire files before making changes
2. Update project management file with every change
3. Fix errors immediately - don't leave broken code
4. Test all functionality before marking tasks complete
5. Commit changes with clear messages

## Technology Stack

- **Language**: Python 3.11+
- **Telegram**: python-telegram-bot library
- **Blockchain**: web3.py for Ethereum/Optimism interaction
- **Async**: asyncio for concurrent operations
- **HTTP**: aiohttp for async HTTP requests
- **Logging**: Python logging module with file handlers

## Project Structure

```
banger/
├── .spec-kit/          # Spec-kit documentation
├── logs/               # Error and application logs
├── bot.steez.py       # Main bot application
├── track_lp.py        # LP tracking module
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variable template
├── tasks.json         # Project management tracking
└── README.md          # Project documentation
```
