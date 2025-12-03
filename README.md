# bot.steez - Velodrome V3 LP Tracking Telegram Bot

A production-ready Telegram bot for tracking Velodrome V3 Liquidity Pool (LP) positions on Optimism. Get real-time balance information, USD valuations, and pool metrics through a simple Telegram interface.

## Features

- **Real-time LP Tracking**: Monitor your Velodrome V3 LP positions on Optimism
- **USD Valuation**: Automatic USD value calculation for your positions
- **Per-User Rate Limiting**: Prevents abuse with configurable cooldown periods
- **Error Logging**: Comprehensive error tracking and logging
- **Graceful Shutdown**: Clean shutdown handling for production deployment

## Prerequisites

- Python 3.11 or higher
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- Optimism RPC endpoint (public or private)
- Velodrome V3 pool contract address
- Wallet address to track

## Installation

1. **Clone the repository**:

```bash
git clone <repository-url>
cd banger
```

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Configure environment variables**:

```bash
cp env.example .env
# Edit .env with your actual values
```

4. **Required Environment Variables**:
   - `TELEGRAM_TOKEN`: Your Telegram bot token (required)
   - `WALLET_ADDRESS`: Wallet address to track LP positions (required)
   - `VELODROME_POOL_ADDRESS`: Velodrome V3 pool contract address (required)
   - `OPTIMISM_RPC_URL`: Optimism RPC endpoint (default: https://mainnet.optimism.io)
   - `COOLDOWN_SECONDS`: Rate limit cooldown in seconds (default: 25)
   - `VELODROME_NFT_MANAGER`: Velodrome NFT position manager address (default provided)

## Usage

### Starting the Bot

```bash
python bot.steez.py
```

The bot will start polling for commands. You should see:

```
The Watcher is alive – /balance to check LP
```

### Commands

#### `/balance`

Retrieve and display your current Velodrome V3 LP position.

**Response includes**:

- Token balances (token0, token1, etc.)
- Total USD value of position
- Pool TVL (Total Value Locked)

**Rate Limiting**: Each user has a cooldown period (default 25 seconds) between balance checks.

## Project Structure

```
banger/
├── .spec-kit/              # Spec-kit documentation
│   ├── constitution.md     # Project principles
│   ├── specification.md    # Detailed requirements
│   └── technical-plan.md   # Technical implementation plan
├── logs/                   # Error and application logs
│   └── errors.log         # Timestamped error log
├── bot.steez.py           # Main bot application
├── track_lp.py            # LP tracking module
├── requirements.txt       # Python dependencies
├── env.example           # Environment variable template
├── tasks.json            # Project management tracking
└── README.md             # This file
```

## Architecture

### Components

1. **Telegram Bot Layer** (`bot.steez.py`)

   - Command handlers
   - Per-user rate limiting
   - Error handling & logging
   - Graceful shutdown

2. **LP Tracking Layer** (`track_lp.py`)

   - Web3 integration with Optimism
   - Velodrome V3 contract interactions
   - NFT position queries
   - USD price conversion

3. **Configuration Layer**

   - Environment variable management
   - Default value handling
   - Configuration validation

4. **Logging Layer**
   - File-based error logging
   - Console output
   - Structured log format

## Development

### Code Standards

- **No string concatenation**: Use f-strings or `.join()` methods
- **No hardcoded values**: All configuration via environment variables
- **Complete implementations**: No TODOs or placeholders
- **Comprehensive error handling**: All errors logged with context

### Project Management

Tasks are tracked in `tasks.json`. Each task includes:

- Task ID and description
- Status (pending, in-progress, done)
- Priority level
- Dependencies
- Notes

## Troubleshooting

### Bot doesn't respond

- Check that `TELEGRAM_TOKEN` is set correctly
- Verify bot is running and connected
- Check logs/errors.log for error messages

### LP balance shows 0 or error

- Verify `WALLET_ADDRESS` is correct
- Check `VELODROME_POOL_ADDRESS` is valid
- Ensure `OPTIMISM_RPC_URL` is accessible
- Check logs/errors.log for detailed error information

### Rate limiting issues

- Adjust `COOLDOWN_SECONDS` in `.env` if needed
- Rate limiting is per-user, not global

## Security

- Never commit `.env` file to version control
- Keep `TELEGRAM_TOKEN` secure
- Use authenticated RPC endpoints in production
- Review error logs regularly for security issues

## Future Enhancements

- Multi-protocol support (Uniswap, Curve, etc.)
- Historical tracking and analytics
- Alert system for price movements
- Impermanent loss calculations
- Web dashboard
- Multi-wallet support
- Database for position history

## License

[Add your license here]

## Support

For issues and questions, please check:

- Error logs in `logs/errors.log`
- Project documentation in `.spec-kit/`
- Code analysis in `CODE_ANALYSIS.md`
