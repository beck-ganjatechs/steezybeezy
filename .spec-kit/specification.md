# Project Specification - bot.steez LP Tracking Bot

## Project Overview

A production-ready Telegram bot for tracking Velodrome V3 Liquidity Pool (LP) positions on Optimism. The bot provides real-time balance information, USD valuations, and pool metrics through a simple Telegram interface.

## Core Requirements

### 1. Telegram Bot Functionality

#### Command: `/balance`

- **Purpose**: Retrieve and display current Velodrome V3 LP position
- **Rate Limiting**: Per-user cooldown (configurable, default 25 seconds)
- **Response Format**:
  - Token balances (token0, token1, etc.)
  - Total USD value of position
  - Pool TVL (Total Value Locked)
  - Formatted in Markdown for readability

#### User Experience

- Immediate "Fetching..." message when command is received
- Clear error messages if something goes wrong
- Rate limit feedback showing remaining cooldown time
- Professional, clean message formatting

### 2. LP Tracking Module (`track_lp.py`)

#### Function: `get_lp_balance_async()`

- **Type**: Async function returning Dict[str, Any]
- **Purpose**: Fetch real-time LP balance data from Velodrome V3
- **Data Sources**:
  - Optimism RPC endpoint (configurable)
  - Velodrome V3 pool contracts
  - Price oracles for USD conversion

#### Return Structure

```python
{
    "token0": "100.5",           # Token 0 balance
    "token1": "50.2",            # Token 1 balance
    "USD_value": "5000.00",      # Total USD value
    "TVL": "1000000.00"          # Pool Total Value Locked
}
```

#### Error Handling

- Network failures: Retry with exponential backoff
- Contract errors: Clear error messages
- Missing data: Graceful degradation
- All errors logged with context

### 3. Rate Limiting System

#### Per-User Rate Limiting

- Track last call time per user ID
- Configurable cooldown period (environment variable)
- Thread-safe implementation using defaultdict
- Clear feedback to users about remaining wait time

#### Implementation

- Use `collections.defaultdict` for per-user tracking
- Check cooldown before processing requests
- Update timestamp after successful request

### 4. Logging & Error Management

#### Error Logging

- File-based logging: `logs/errors.log`
- Timestamped entries with user context
- Exception stack traces for debugging
- Console output for development

#### Log Format

```
YYYY-MM-DDTHH:MM:SS - User: <user_id> - <error_message>
```

#### Error Types to Log

- LP fetch failures
- Network errors
- Contract interaction errors
- Unexpected exceptions
- Rate limit violations

### 5. Configuration Management

#### Environment Variables

- `TELEGRAM_TOKEN`: Bot authentication token (required)
- `COOLDOWN_SECONDS`: Rate limit cooldown (default: 25)
- `OPTIMISM_RPC_URL`: Optimism network RPC endpoint
- `VELODROME_POOL_ADDRESS`: Velodrome V3 pool contract address
- `WALLET_ADDRESS`: Wallet address to track LP positions

#### Configuration Files

- `.env.example`: Template with all required variables
- No hardcoded values in code
- Validation on startup

### 6. Graceful Shutdown

#### Signal Handling

- Handle SIGINT (Ctrl+C)
- Handle SIGTERM (system shutdown)
- Stop bot polling gracefully
- Close connections cleanly
- Log shutdown events

### 7. Code Quality Requirements

#### String Formatting

- **NEVER use concatenation** (`+` operator)
- Use f-strings or `.join()` methods
- Use list comprehensions for building messages

#### Error Handling

- Try-except blocks around all external calls
- Specific error types where possible
- Never expose sensitive information in errors
- User-friendly error messages

#### Async Operations

- All I/O operations must be async
- Proper await usage
- No blocking operations in async context

## Non-Functional Requirements

### Performance

- Response time: < 5 seconds for balance queries
- Support concurrent users (async architecture)
- Efficient rate limiting (O(1) lookup)

### Reliability

- Handle network failures gracefully
- Retry mechanism for transient errors
- No data loss on errors
- Always respond to user (even on errors)

### Security

- No credentials in code
- Environment variable validation
- Input validation on all commands
- Per-user rate limiting prevents abuse

### Maintainability

- Clear code structure
- Comprehensive comments
- Project management file tracking
- Documentation for setup and usage

## Future Enhancements (Out of Scope for MVP)

1. Multi-protocol support (Uniswap, Curve, etc.)
2. Historical tracking and analytics
3. Alert system for price movements
4. Impermanent loss calculations
5. Web dashboard
6. Multi-wallet support
7. Database for position history

## Success Criteria

1. Bot responds to `/balance` command
2. Returns real LP data from Velodrome V3
3. Per-user rate limiting works correctly
4. All errors are logged appropriately
5. Graceful shutdown works
6. No string concatenation in code
7. All configuration via environment variables
8. Production-ready error handling
