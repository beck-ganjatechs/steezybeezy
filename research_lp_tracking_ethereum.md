# Research: Liquidity Pool (LP) Tracking on Ethereum Chain

## Executive Summary

Liquidity pool tracking on Ethereum is essential for effective DeFi portfolio management. This research covers platforms, tools, APIs, and technical approaches for monitoring LP positions on the Ethereum blockchain.

## Key Platforms & Tools

### 1. PoolShark.dev

- **Focus**: Uniswap v3 and v4 liquidity positions
- **Features**:
  - Unified dashboard for multiple positions
  - Real-time profit and loss tracking
  - Automatic position refreshes (every few minutes)
  - Multi-chain support (Ethereum, Arbitrum, Base, Optimism, Polygon)
- **Pricing**: Free plan (2 positions), premium plans available
- **URL**: https://www.poolshark.dev

### 2. Metrix Finance

- **Focus**: Advanced analytics for concentrated liquidity
- **Features**:
  - Smart pool discovery across multiple DEXs
  - Advanced position simulation
  - Real-time performance tracking
  - Supports Uniswap, QuickSwap, PancakeSwap, SushiSwap
- **URL**: https://docs.metrix.finance

### 3. Liquidytics

- **Focus**: Automated LP position tracking
- **Features**:
  - Wallet connection for position monitoring
  - Real-time analytics
  - Multi-platform support
- **Status**: Currently in beta, Ethereum support coming soon
- **URL**: https://liquidytics.xyz

### 4. ChainUnified

- **Focus**: DEX analytics for Ethereum Mainnet
- **Features**:
  - Real-time pair dashboards (price, volume, liquidity, FDV)
  - Smart money tracking
  - Whale alerts
  - New pair listing notifications
  - Automated alerts for honeypots, liquidity changes, contract upgrades
- **URL**: https://chainunified.com/dex-analytics/ethereum

### 5. Dune Analytics

- **Focus**: Custom queries and analytics
- **Features**:
  - Custom SQL queries on Ethereum data
  - Extract data from smart contracts
  - Analyze liquidity pool metrics (size, pairs, volumes, fees)
  - Deep protocol insights
- **URL**: https://dune.com

### 6. Zapper

- **Focus**: DeFi portfolio management
- **Features**:
  - Wallet monitoring interface
  - Displays balances, LP positions, staked assets, NFTs
  - Comprehensive DeFi portfolio view
- **URL**: https://zapper.fi

### 7. Liquid Yield

- **Focus**: Pool Explorer and education
- **Features**:
  - Expected returns for Uniswap and SushiSwap pools
  - Education Center (Ethereum, DeFi, liquidity provision)
- **URL**: https://www.liquidyield.finance

### 8. MirrorTracker

- **Focus**: Uniswap v3 concentrated liquidity
- **Features**:
  - Analyze and manage liquidity positions
  - Position management tools
- **URL**: https://www.mirrortracker.com/tools/Uniswap

### 9. Gecko Terminal's Dex Tracker

- **Focus**: Simplified pool monitoring
- **Features**:
  - Integrated with block explorers
  - Key pool details and live charts
  - Specific pair tracking
- **URL**: https://www.geckoterminal.com

## Technical Implementation Approaches

### Data Sources

#### 1. The Graph Protocol

- **Purpose**: Decentralized indexing protocol for blockchain data
- **Use Case**: Query Uniswap and other DEX subgraphs
- **Benefits**:
  - Pre-indexed blockchain data
  - GraphQL API
  - Real-time updates
  - Historical data access
- **Implementation**: Query subgraphs for pool data, token pairs, volumes, fees

#### 2. Direct Smart Contract Interaction

- **Purpose**: Read LP token balances and pool state directly
- **Methods**:
  - Web3.py / Web3.js for contract calls
  - Read ERC20 LP token balances
  - Query pool contracts for reserves, prices, fees
  - Monitor events (Mint, Burn, Swap, Sync)
- **Key Events to Track**:
  - `Mint`: New liquidity added
  - `Burn`: Liquidity removed
  - `Swap`: Token swaps (affects reserves)
  - `Sync`: Reserve updates

#### 3. RPC Providers

- **Services**: Infura, Alchemy, QuickNode, public RPC endpoints
- **Use Cases**:
  - Direct blockchain queries
  - Event log filtering
  - Contract state reads
  - Transaction monitoring

### Key Metrics to Track

1. **LP Token Balance**: Amount of LP tokens held
2. **Underlying Token Amounts**: Actual token reserves in pool
3. **USD Value**: Total value of LP position in USD
4. **TVL (Total Value Locked)**: Total liquidity in the pool
5. **Fees Earned**: Accumulated trading fees
6. **Impermanent Loss**: Difference between holding vs. providing liquidity
7. **APR/APY**: Annual percentage rate/yield
8. **Price Impact**: Effect of large swaps on price
9. **Volume**: Trading volume over time periods
10. **Liquidity Distribution**: For concentrated liquidity (Uniswap v3)

### Common DEX Protocols on Ethereum

1. **Uniswap** (v2, v3, v4)

   - Most popular DEX
   - v3: Concentrated liquidity
   - v4: Hooks and customization

2. **Curve Finance**

   - Stablecoin-focused pools
   - Low slippage for similar assets

3. **Balancer**

   - Multi-token pools
   - Weighted pools

4. **SushiSwap**

   - Fork of Uniswap v2
   - Additional features

5. **Velodrome** (Optimism, but similar patterns)
   - V3 concentrated liquidity
   - Gauge-based rewards

## API & Integration Options

### The Graph Subgraphs

- **Uniswap v2**: `uniswap/uniswap-v2`
- **Uniswap v3**: `uniswap-v3/uniswap-v3`
- **SushiSwap**: `sushi-v2/sushiswap-ethereum`
- **Curve**: Various Curve subgraphs

### Example Query Structure

```graphql
{
  pools(where: { token0: "0x...", token1: "0x..." }) {
    id
    token0 {
      symbol
      decimals
    }
    token1 {
      symbol
      decimals
    }
    totalValueLockedUSD
    volumeUSD
    feesUSD
  }
}
```

### Direct Contract Calls

- **LP Token Contract**: ERC20 balanceOf(address)
- **Pool Contract**: getReserves(), token0(), token1()
- **Price Oracle**: Get current price ratios

## Implementation Considerations

### 1. Rate Limiting

- RPC providers have rate limits
- Implement caching for frequently accessed data
- Use batch requests when possible
- Consider cooldown mechanisms (as seen in bot.steez.py)

### 2. Data Accuracy

- Price feeds: Use Chainlink oracles or DEX aggregators
- USD conversion: Use stablecoin pairs or price APIs
- Real-time vs. cached: Balance freshness vs. performance

### 3. Multi-Pool Tracking

- Track multiple positions across different pools
- Aggregate total portfolio value
- Compare performance across pools

### 4. Event Monitoring

- WebSocket connections for real-time updates
- Polling intervals for balance checks
- Event log filtering for specific addresses

### 5. Error Handling

- Network failures
- Contract reverts
- Invalid pool addresses
- Missing price data

## Recommended Stack for Custom Implementation

### Python

- **web3.py**: Ethereum interaction
- **requests**: HTTP API calls
- **asyncio**: Async operations
- **pandas**: Data analysis (optional)

### JavaScript/TypeScript

- **ethers.js** or **viem**: Ethereum interaction
- **axios**: HTTP requests
- **The Graph SDK**: Subgraph queries

### Data Storage

- **SQLite**: Local position tracking
- **PostgreSQL**: Multi-user, historical data
- **Redis**: Caching layer

## Security Considerations

1. **Private Keys**: Never expose in code, use environment variables
2. **RPC Endpoints**: Use authenticated endpoints when possible
3. **Input Validation**: Validate addresses and contract calls
4. **Rate Limiting**: Prevent abuse and API exhaustion
5. **Error Messages**: Don't expose sensitive information

## Cost Considerations

1. **RPC Calls**: Free tier limits, paid tiers for production
2. **The Graph**: Free tier available, paid for high volume
3. **Storage**: Minimal for position tracking
4. **Compute**: Lightweight for basic tracking

## Future Enhancements

1. **Multi-chain Support**: Track across Ethereum, L2s, sidechains
2. **Historical Analysis**: Track performance over time
3. **Alerts**: Notify on significant changes
4. **Automation**: Rebalance recommendations
5. **Portfolio Analytics**: Compare against benchmarks

## References

- PoolShark.dev: https://www.poolshark.dev
- Metrix Finance: https://docs.metrix.finance
- ChainUnified: https://chainunified.com
- Dune Analytics: https://dune.com
- The Graph: https://thegraph.com
- Uniswap Docs: https://docs.uniswap.org
- Web3.py: https://web3py.readthedocs.io
- Ethers.js: https://docs.ethers.org

## Notes

- Current bot implementation (bot.steez.py) tracks Velodrome V3 LP
- Similar patterns can be applied to Ethereum mainnet pools
- Consider implementing multi-pool tracking for comprehensive portfolio management
- Real-time updates may require WebSocket connections or frequent polling
