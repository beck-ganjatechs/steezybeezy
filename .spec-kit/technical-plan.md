# Technical Implementation Plan - bot.steez LP Tracking Bot

## Architecture Overview

### System Components

1. **Telegram Bot Layer** (`bot.steez.py`)

   - Command handlers
   - Rate limiting logic
   - User interaction
   - Error handling & logging

2. **LP Tracking Layer** (`track_lp.py`)

   - Web3 integration
   - Contract interactions
   - Data fetching & processing
   - USD price conversion

3. **Configuration Layer**

   - Environment variables
   - Default values
   - Validation

4. **Logging Layer**
   - File-based error logging
   - Console output
   - Structured log format

## Technology Stack

### Core Dependencies

- **python-telegram-bot** (>=20.0): Telegram Bot API wrapper
- **web3** (>=6.0.0): Ethereum/Optimism blockchain interaction
- **aiohttp** (>=3.9.0): Async HTTP client for API calls

### Python Version

- Python 3.11+ (for modern async features)

## Implementation Details

### 1. Telegram Bot Implementation

#### Application Setup

```python
Application.builder().token(TELEGRAM_TOKEN).build()
```

#### Command Handler

- Register `/balance` command
- Async handler function
- User ID extraction for rate limiting
- Error handling wrapper

#### Rate Limiting

- `defaultdict(float)` for per-user timestamps
- Time-based cooldown check
- User feedback on rate limit

#### Message Formatting

- Use list building, then `.join()`
- Markdown formatting for readability
- Structured token display

### 2. LP Tracking Implementation

#### Web3 Connection

- Connect to Optimism RPC endpoint
- Async Web3 provider (HTTPProvider with async support)
- Error handling for connection failures

#### Contract Interaction

- Velodrome V3 pool contract ABI
- Read LP token balance for wallet
- Get pool reserves
- Calculate token amounts

#### Price Conversion

- Use DEX aggregator or oracle for USD prices
- Calculate total USD value
- Format to 2 decimal places

#### Data Structure

- Return dictionary with all required fields
- Handle missing data gracefully
- Error dictionary format for failures

### 3. Rate Limiting System

#### Data Structure

```python
from collections import defaultdict
user_last_call = defaultdict(float)
```

#### Algorithm

1. Get current timestamp
2. Check user's last call time
3. Calculate time difference
4. Compare to cooldown period
5. Allow or deny based on result

#### User Feedback

- Show remaining seconds if rate limited
- Update timestamp after successful request

### 4. Logging System

#### Setup

- Create `logs/` directory if missing
- File handler: `logs/errors.log`
- Console handler: stdout
- Format: timestamp, level, message

#### Error Logging Function

- Timestamp generation
- User context inclusion
- File append operation
- Exception handling for log failures

### 5. Configuration

#### Environment Variables

- Load with `os.getenv()`
- Default values where appropriate
- Validation on startup
- Clear error messages for missing required vars

#### Required Variables

- `TELEGRAM_TOKEN`: No default, must be set
- `COOLDOWN_SECONDS`: Default 25
- `OPTIMISM_RPC_URL`: Required for LP tracking
- `VELODROME_POOL_ADDRESS`: Required for LP tracking
- `WALLET_ADDRESS`: Required for LP tracking

### 6. Error Handling Strategy

#### Network Errors

- Retry with exponential backoff (3 attempts)
- Timeout handling (10 seconds)
- Clear error messages to user

#### Contract Errors

- Validate contract address format
- Handle revert reasons
- Log full error details

#### User Errors

- Rate limit violations: Friendly message
- Invalid commands: Ignore or help message
- Missing data: Informative error

### 7. Graceful Shutdown

#### Signal Handlers

- `signal.SIGINT`: Ctrl+C
- `signal.SIGTERM`: System shutdown
- Stop polling gracefully
- Log shutdown event

#### Cleanup

- Stop application polling
- Close Web3 connections
- Flush log buffers
- Exit cleanly

## File Structure

```
banger/
├── .spec-kit/
│   ├── constitution.md
│   ├── specification.md
│   └── technical-plan.md
├── logs/
│   └── errors.log
├── bot.steez.py          # Main bot (118 lines, complete)
├── track_lp.py           # LP tracking (needs implementation)
├── requirements.txt      # Dependencies
├── .env.example          # Environment template
├── .env                  # Actual env vars (gitignored)
├── tasks.json            # Project management
├── CODE_ANALYSIS.md      # Analysis document
├── research_lp_tracking_ethereum.md
└── LP_MANAGEMENT_STRATEGIES.md
```

## Implementation Phases

### Phase 1: Core LP Tracking (Current Priority)

1. Implement `get_lp_balance_async()` in `track_lp.py`
2. Web3 connection to Optimism
3. Contract interaction for LP balance
4. Price fetching for USD conversion
5. Error handling and retries

### Phase 2: Bot Integration

1. Connect bot to LP tracking module
2. Format response messages
3. Test end-to-end flow
4. Error message formatting

### Phase 3: Polish & Production

1. Complete error logging
2. Environment variable validation
3. Graceful shutdown testing
4. Documentation updates

## Velodrome V3 Specifics

### Pool Contract

- Velodrome V3 uses Uniswap V3-style concentrated liquidity
- Need pool contract address
- LP token is NFT (position token)
- Need to query positions for wallet

### Key Functions

- `balanceOf(address)`: Check LP token balance
- `positions(tokenId)`: Get position details
- `slot0()`: Get pool state (sqrtPriceX96, tick)
- `liquidity()`: Get current liquidity

### Data Requirements

- Wallet address to check
- Pool contract address
- RPC endpoint for Optimism

## Testing Strategy

### Unit Tests (Future)

- Rate limiting logic
- Message formatting
- Error handling

### Integration Tests (Future)

- End-to-end bot command
- LP data fetching
- Error scenarios

### Manual Testing (Current)

- Test `/balance` command
- Verify rate limiting
- Check error handling
- Test graceful shutdown

## Security Considerations

1. **Token Security**: Never log or expose TELEGRAM_TOKEN
2. **RPC Security**: Use authenticated RPC if possible
3. **Input Validation**: Validate all user inputs
4. **Rate Limiting**: Prevent abuse and DoS
5. **Error Messages**: Don't expose sensitive info

## Performance Optimizations

1. **Async Operations**: All I/O is async
2. **Connection Pooling**: Reuse Web3 connections
3. **Caching**: Cache price data (future enhancement)
4. **Batch Requests**: Group contract calls (future)

## Deployment Considerations

1. **Process Management**: Use systemd or PM2
2. **Log Rotation**: Implement log rotation
3. **Monitoring**: Monitor error rates
4. **Backup**: Backup configuration files
5. **Updates**: Plan for dependency updates
