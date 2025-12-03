# Under the Hood: How LP Tracking Platforms Work Technically

## Overview

This document explains the technical implementation details, data flow, and architecture of how major liquidity pool tracking platforms operate under the hood.

## Core Technical Architecture

### Data Flow Pipeline

```
Blockchain (Ethereum)
    ↓
[RPC Nodes / Indexers]
    ↓
[Data Extraction Layer]
    ↓
[Processing & Aggregation]
    ↓
[Storage & Caching]
    ↓
[API / Frontend]
```

## Platform-Specific Technical Details

### 1. Dune Analytics

#### Architecture

- **Data Indexing**: Runs full Ethereum nodes or uses RPC providers
- **Storage**: PostgreSQL database with custom schema
- **Query Engine**: SQL-based query interface
- **Indexing Method**: Event log parsing and transaction analysis

#### How It Works

1. **Blockchain Indexing**:

   - Monitors all Ethereum blocks in real-time
   - Extracts event logs from smart contracts
   - Parses transaction data and internal calls
   - Stores structured data in PostgreSQL tables

2. **Data Schema**:

   ```sql
   -- Example tables (conceptual)
   CREATE TABLE ethereum_logs (
       block_number BIGINT,
       transaction_hash VARCHAR(66),
       contract_address VARCHAR(42),
       event_name VARCHAR(100),
       event_data JSONB,
       timestamp TIMESTAMP
   );

   CREATE TABLE uniswap_pools (
       pool_address VARCHAR(42),
       token0 VARCHAR(42),
       token1 VARCHAR(42),
       reserve0 NUMERIC,
       reserve1 NUMERIC,
       total_supply NUMERIC,
       fee_tier INTEGER
   );
   ```

3. **Query Processing**:

   - Users write SQL queries against indexed data
   - Queries can join across multiple protocols
   - Supports aggregations, time-series analysis, and complex joins
   - Results cached for performance

4. **Real-time Updates**:
   - Continuous block processing
   - Incremental updates to tables
   - Materialized views for common queries

#### Technical Stack

- **Backend**: PostgreSQL, Python/Go for indexing
- **Frontend**: React with SQL editor
- **Infrastructure**: Kubernetes, distributed systems
- **RPC**: Multiple providers for redundancy

#### Data Sources

- Direct blockchain RPC calls
- Event log filtering
- Transaction trace analysis
- Contract state reads

---

### 2. Zapper

#### Architecture

- **Wallet Scanning**: Multi-chain address analysis
- **Protocol Adapters**: Modular system for each DeFi protocol
- **Data Aggregation**: Unified portfolio view
- **Real-time Updates**: WebSocket + polling hybrid

#### How It Works

1. **Wallet Address Analysis**:

   ```javascript
   // Pseudocode for wallet scanning
   async function scanWallet(address) {
     const results = {
       tokens: [],
       lpPositions: [],
       staked: [],
       nfts: [],
     };

     // Scan for ERC20 tokens
     for (const token of knownTokens) {
       const balance = await contract.balanceOf(address);
       if (balance > 0) {
         results.tokens.push({ token, balance });
       }
     }

     // Scan for LP positions
     for (const protocol of protocols) {
       const positions = await protocol.getPositions(address);
       results.lpPositions.push(...positions);
     }

     return results;
   }
   ```

2. **Protocol Adapters**:

   - Each DeFi protocol has a custom adapter
   - Adapters know how to:
     - Identify LP tokens for that protocol
     - Calculate position value
     - Extract underlying token amounts
     - Get fee earnings

   ```typescript
   interface ProtocolAdapter {
     name: string;
     getPositions(address: string): Promise<LPPosition[]>;
     getPoolInfo(poolAddress: string): Promise<PoolInfo>;
     calculateValue(position: LPPosition): Promise<USDValue>;
   }
   ```

3. **LP Position Detection**:

   - Scans wallet for LP token balances
   - For each LP token found:
     - Identifies the pool contract
     - Calls `getReserves()` or equivalent
     - Calculates user's share: `(lpBalance / totalSupply) * reserves`
     - Fetches current prices for USD conversion

4. **Price Aggregation**:

   - Uses multiple price sources (Chainlink, DEX aggregators, CoinGecko)
   - Weighted average for accuracy
   - Fallback mechanisms for missing prices

5. **Caching Strategy**:
   - Redis for frequently accessed data
   - TTL based on data volatility:
     - Token balances: 30 seconds
     - Pool reserves: 15 seconds
     - Prices: 10 seconds
     - Historical data: 1 hour

#### Technical Stack

- **Backend**: Node.js/TypeScript
- **Blockchain**: ethers.js, viem
- **Storage**: PostgreSQL, Redis
- **APIs**: REST + GraphQL
- **Real-time**: WebSocket connections

#### Data Sources

- Direct contract calls via RPC
- The Graph subgraphs (for some protocols)
- Price APIs (CoinGecko, CoinMarketCap)
- Custom indexing for unsupported protocols

---

### 3. PoolShark.dev

#### Architecture

- **Position URL Parsing**: Extracts position data from Uniswap URLs
- **Position Manager Contract**: Uses Uniswap's NonfungiblePositionManager
- **Real-time Tracking**: Polling-based updates
- **Multi-chain Support**: Separate indexers per chain

#### How It Works

1. **Uniswap v3 Position Tracking**:

   ```python
   # Pseudocode for Uniswap v3 position tracking
   def get_position_info(token_id, chain):
       # Uniswap v3 positions are NFTs (ERC721)
       position_manager = get_position_manager_contract(chain)

       # Get position details from NFT
       position = position_manager.positions(token_id)

       # position contains:
       # - token0: address
       # - token1: address
       # - fee: uint24
       # - tickLower: int24
       # - tickUpper: int24
       # - liquidity: uint128

       # Get current pool state
       pool = get_pool_contract(position.token0, position.token1, position.fee)
       slot0 = pool.slot0()  # Contains sqrtPriceX96, tick

       # Calculate token amounts from liquidity
       amount0, amount1 = calculate_amounts_from_liquidity(
           position.liquidity,
           position.tickLower,
           position.tickUpper,
           slot0.tick,
           slot0.sqrtPriceX96
       )

       # Get fees earned
       fees0, fees1 = position_manager.collect(
           token_id,
           recipient=address,
           amount0Max=uint128(-1),
           amount1Max=uint128(-1)
       )

       return {
           'token0_amount': amount0,
           'token1_amount': amount1,
           'fees_earned_0': fees0,
           'fees_earned_1': fees1,
           'current_price': calculate_price(slot0.sqrtPriceX96),
           'in_range': position.tickLower <= slot0.tick <= position.tickUpper
       }
   ```

2. **Position URL Parsing**:

   - Uniswap v3 position URLs contain: `tokenId` and `chainId`
   - Extracts these parameters
   - Validates position exists
   - Tracks position by tokenId

3. **P&L Calculation**:

   ```python
   def calculate_pnl(position, initial_investment):
       current_value = (
           position.token0_amount * price0 +
           position.token1_amount * price1 +
           position.fees_earned_0 * price0 +
           position.fees_earned_1 * price1
       )

       # Calculate what holding tokens would be worth
       hold_value = calculate_hold_value(initial_investment, price_changes)

       pnl = current_value - initial_investment
       impermanent_loss = current_value - hold_value

       return {
           'pnl': pnl,
           'pnl_percent': (pnl / initial_investment) * 100,
           'impermanent_loss': impermanent_loss,
           'fees_earned': fees_value
       }
   ```

4. **Update Mechanism**:
   - Polls position data every 2-5 minutes
   - Updates on-chain state changes
   - Recalculates P&L on each update

#### Technical Stack

- **Backend**: Likely Node.js or Python
- **Blockchain**: web3.js/ethers.js or web3.py
- **Storage**: Database for position tracking
- **Frontend**: React for dashboard

---

### 4. Metrix Finance

#### Architecture

- **Pool Discovery Engine**: Scans all pools across DEXs
- **Simulation Engine**: Models position performance
- **Analytics Engine**: Real-time position tracking
- **Multi-DEX Support**: Protocol-specific adapters

#### How It Works

1. **Pool Discovery**:

   ```python
   # Pseudocode for pool discovery
   async def discover_pools():
       pools = []

       for dex in supported_dexs:
           factory = get_factory_contract(dex)

           # Get all pools from factory
           pool_count = await factory.allPoolsLength()

           for i in range(pool_count):
               pool_address = await factory.allPools(i)
               pool_info = await analyze_pool(pool_address, dex)

               # Calculate metrics
               metrics = {
                   'apr': calculate_apr(pool_info),
                   'volume_24h': get_volume(pool_info),
                   'tvl': get_tvl(pool_info),
                   'fees_24h': get_fees(pool_info),
                   'risk_score': calculate_risk(pool_info)
               }

               pools.append({
                   'address': pool_address,
                   'dex': dex,
                   'info': pool_info,
                   'metrics': metrics
               })

       # Filter and rank pools
       return filter_and_rank_pools(pools)
   ```

2. **Position Simulation**:

   ```python
   def simulate_position(pool, amount, price_range=None):
       # Get historical price data
       price_history = get_price_history(pool.token0, pool.token1, days=30)

       # Simulate different scenarios
       scenarios = []

       for price_change in [-50, -25, -10, 0, 10, 25, 50]:  # percent
           simulated_price = current_price * (1 + price_change / 100)

           # Calculate position value at this price
           position_value = calculate_position_value(
               amount, simulated_price, price_range
           )

           # Calculate fees earned (based on historical volume)
           fees_earned = estimate_fees(amount, pool.volume_24h, days=30)

           # Calculate impermanent loss
           hold_value = amount * (1 + price_change / 100)
           il = position_value - hold_value

           scenarios.append({
               'price_change': price_change,
               'position_value': position_value,
               'fees_earned': fees_earned,
               'impermanent_loss': il,
               'total_return': position_value + fees_earned - amount
           })

       return scenarios
   ```

3. **Real-time Tracking**:
   - Monitors wallet addresses for LP positions
   - Tracks pool state changes
   - Calculates metrics in real-time
   - Updates dashboard automatically

#### Technical Stack

- **Backend**: Likely Python or Node.js
- **Data Processing**: Historical data analysis
- **Simulation**: Mathematical models for IL and fees
- **Storage**: Time-series database for historical data

---

### 5. ChainUnified

#### Architecture

- **DEX Aggregation**: Monitors multiple DEXs simultaneously
- **On-chain Analytics**: Tracks wallet flows and behaviors
- **Alert System**: Real-time notifications
- **Data Indexing**: Custom indexing infrastructure

#### How It Works

1. **DEX Monitoring**:

   ```python
   # Pseudocode for DEX monitoring
   async def monitor_dex_pairs():
       for dex in monitored_dexs:
           factory = get_factory(dex)

           # Listen for new pair creation events
           factory.on('PairCreated', async (event) => {
               pair_address = event.pair
               token0 = event.token0
               token1 = event.token1

               # Analyze new pair
               analysis = await analyze_pair(pair_address, token0, token1)

               # Check for honeypots, rugs, etc.
               risk_score = check_risks(analysis)

               if risk_score > threshold:
                   alert('New pair created', analysis)
           })
   ```

2. **Smart Money Tracking**:

   - Identifies profitable wallets
   - Tracks their transactions
   - Monitors their LP positions
   - Alerts when they enter/exit pools

3. **Liquidity Analysis**:

   ```python
   def analyze_liquidity(pool_address):
       # Get current reserves
       reserves = get_reserves(pool_address)

       # Track liquidity changes over time
       liquidity_history = get_liquidity_history(pool_address)

       # Detect large changes
       recent_change = reserves - liquidity_history[-24]  # 24h ago

       if abs(recent_change) > threshold:
           alert('Significant liquidity change', {
               'change': recent_change,
               'percent': (recent_change / liquidity_history[-24]) * 100
           })
   ```

4. **Whale Detection**:
   - Monitors large transactions
   - Tracks wallet balances
   - Identifies coordinated movements
   - Alerts on significant activity

#### Technical Stack

- **Backend**: Likely Go or Python for performance
- **Event Monitoring**: WebSocket connections to nodes
- **Analytics**: Real-time stream processing
- **Storage**: Time-series database

---

### 6. Liquidytics

#### Architecture

- **Wallet Connection**: Web3 wallet integration
- **Automatic Detection**: Scans for LP positions
- **Multi-protocol Support**: Various DEX protocols
- **Analytics Dashboard**: Performance metrics

#### How It Works

1. **Wallet Scanning**:

   - User connects wallet (MetaMask, WalletConnect)
   - Scans wallet for LP tokens
   - Identifies protocols automatically
   - Aggregates all positions

2. **Position Detection**:

   ```python
   async def detect_lp_positions(wallet_address):
       positions = []

       # Known LP token patterns
       lp_patterns = {
           'uniswap_v2': detect_uniswap_v2_lp,
           'uniswap_v3': detect_uniswap_v3_nft,
           'curve': detect_curve_lp,
           'balancer': detect_balancer_lp
       }

       for protocol, detector in lp_patterns.items():
           protocol_positions = await detector(wallet_address)
           positions.extend(protocol_positions)

       return positions
   ```

3. **Performance Tracking**:
   - Tracks position value over time
   - Calculates returns
   - Monitors fees earned
   - Tracks impermanent loss

---

### 7. Liquid Yield

#### Architecture

- **Pool Explorer**: Database of all pools
- **Return Calculations**: APR/APY estimation
- **Education**: Content delivery system

#### How It Works

1. **Pool Database**:

   - Maintains list of all known pools
   - Updates pool metrics regularly
   - Calculates expected returns

2. **Return Calculation**:
   ```python
   def calculate_expected_return(pool):
       # Get 24h volume
       volume_24h = get_volume_24h(pool)

       # Get fee tier
       fee_rate = pool.fee_tier / 1_000_000  # 0.3% = 0.003

       # Calculate daily fees
       daily_fees = volume_24h * fee_rate

       # Calculate LP share (if user provides liquidity)
       tvl = get_tvl(pool)
       user_share = user_liquidity / tvl
       daily_user_fees = daily_fees * user_share

       # Annualize
       apr = (daily_user_fees * 365) / user_liquidity

       # Account for impermanent loss (simplified)
       expected_il = estimate_impermanent_loss(pool.volatility)
       net_apr = apr - expected_il

       return {
           'apr': apr,
           'net_apr': net_apr,
           'daily_fees': daily_user_fees
       }
   ```

---

### 8. MirrorTracker

#### Architecture

- **Uniswap v3 Focus**: Specialized for concentrated liquidity
- **Position Analysis**: Detailed position metrics
- **Range Management**: Price range optimization

#### How It Works

1. **Position Analysis**:

   - Reads Uniswap v3 NFT positions
   - Calculates token amounts in range
   - Monitors if position is in/out of range
   - Suggests range adjustments

2. **Range Optimization**:
   ```python
   def optimize_range(current_range, price, volatility):
       # Calculate optimal range based on:
       # - Current price
       # - Historical volatility
       # - Fee tier
       # - User risk tolerance

       optimal_width = calculate_width(volatility, fee_tier)
       optimal_lower = price * (1 - optimal_width / 2)
       optimal_upper = price * (1 + optimal_width / 2)

       return {
           'lower': optimal_lower,
           'upper': optimal_upper,
           'width': optimal_width
       }
   ```

---

### 9. Gecko Terminal

#### Architecture

- **Block Explorer Integration**: Uses existing block explorer APIs
- **Pool Data Aggregation**: Collects from multiple sources
- **Chart Rendering**: Real-time price/volume charts

#### How It Works

1. **Data Aggregation**:

   - Integrates with block explorers
   - Uses DEX APIs where available
   - Aggregates pool data from multiple sources

2. **Chart Generation**:
   - Time-series data collection
   - Real-time updates via WebSocket
   - Chart rendering (likely Chart.js or similar)

---

## Common Technical Patterns

### 1. Data Indexing

All platforms need to index blockchain data:

```python
# Generic indexing pattern
async def index_blockchain():
    latest_block = await rpc.eth.block_number

    for block_num in range(start_block, latest_block):
        block = await rpc.eth.get_block(block_num, full_transactions=True)

        for tx in block.transactions:
            # Extract relevant data
            if is_dex_transaction(tx):
                process_dex_tx(tx)

            # Process event logs
            receipt = await rpc.eth.get_transaction_receipt(tx.hash)
            for log in receipt.logs:
                if is_relevant_event(log):
                    process_event(log)
```

### 2. LP Position Calculation

Standard pattern for calculating LP position value:

```python
def calculate_lp_position_value(lp_balance, pool_address):
    # Get LP token contract
    lp_token = get_erc20_contract(lp_address)
    total_supply = lp_token.totalSupply()

    # Get pool contract
    pool = get_pool_contract(pool_address)
    reserve0, reserve1 = pool.getReserves()

    # Calculate user's share
    user_share = lp_balance / total_supply

    # Calculate underlying token amounts
    user_token0 = reserve0 * user_share
    user_token1 = reserve1 * user_share

    # Get prices
    price0 = get_price(token0_address)
    price1 = get_price(token1_address)

    # Calculate USD value
    usd_value = (user_token0 * price0) + (user_token1 * price1)

    return {
        'token0_amount': user_token0,
        'token1_amount': user_token1,
        'usd_value': usd_value
    }
```

### 3. Uniswap v3 Position Calculation

More complex due to concentrated liquidity:

```python
def calculate_uniswap_v3_position(token_id):
    # Get position from NFT
    position = position_manager.positions(token_id)

    # Get current pool state
    pool = get_pool(position.token0, position.token1, position.fee)
    slot0 = pool.slot0()
    current_tick = slot0.tick
    sqrt_price = slot0.sqrtPriceX96

    # Check if in range
    in_range = position.tickLower <= current_tick <= position.tickUpper

    if in_range:
        # Calculate amounts from liquidity
        amount0, amount1 = get_amounts_for_liquidity(
            position.liquidity,
            position.tickLower,
            position.tickUpper,
            current_tick,
            sqrt_price
        )
    else:
        # All in one token
        if current_tick < position.tickLower:
            amount0 = get_amount0_for_liquidity(
                position.liquidity,
                position.tickLower,
                position.tickUpper
            )
            amount1 = 0
        else:
            amount0 = 0
            amount1 = get_amount1_for_liquidity(
                position.liquidity,
                position.tickLower,
                position.tickUpper
            )

    return {
        'amount0': amount0,
        'amount1': amount1,
        'in_range': in_range,
        'liquidity': position.liquidity
    }
```

### 4. Price Fetching

Multiple sources for accuracy:

```python
async def get_token_price(token_address):
    sources = [
        get_chainlink_price,
        get_dex_price,
        get_coingecko_price,
        get_uniswap_price
    ]

    prices = []
    for source in sources:
        try:
            price = await source(token_address)
            if price:
                prices.append(price)
        except:
            continue

    # Weighted average or median
    return calculate_median(prices)  # or weighted average
```

### 5. Caching Strategy

```python
# Redis caching pattern
async def get_cached_or_fetch(key, fetch_func, ttl=60):
    cached = await redis.get(key)
    if cached:
        return json.loads(cached)

    data = await fetch_func()
    await redis.setex(key, ttl, json.dumps(data))
    return data
```

## Infrastructure Requirements

### 1. RPC Nodes

- **Full nodes**: For reliable data access
- **Multiple providers**: Redundancy
- **Rate limiting**: Respect API limits
- **WebSocket**: For real-time updates

### 2. Database

- **PostgreSQL**: For structured data
- **Time-series DB**: For historical metrics (InfluxDB, TimescaleDB)
- **Redis**: For caching
- **Indexing**: Proper indexes for query performance

### 3. Compute

- **Background workers**: For data processing
- **API servers**: For user requests
- **Real-time processors**: For WebSocket updates
- **Scaling**: Horizontal scaling for load

### 4. Monitoring

- **Health checks**: RPC node status
- **Error tracking**: Sentry or similar
- **Performance metrics**: Response times, throughput
- **Alerting**: For critical failures

## Cost Considerations

1. **RPC Calls**:

   - Free tiers: 100-300k requests/month
   - Paid: $0.0001-0.001 per request
   - Can be expensive at scale

2. **Infrastructure**:

   - Database hosting
   - Compute resources
   - Bandwidth

3. **Data Storage**:
   - Historical data grows quickly
   - Compression and archiving needed

## Security Considerations

1. **API Keys**: Secure storage, rotation
2. **Rate Limiting**: Prevent abuse
3. **Input Validation**: Sanitize user inputs
4. **Error Handling**: Don't expose internals
5. **Access Control**: Authentication/authorization

## Performance Optimization

1. **Batch Requests**: Group RPC calls
2. **Caching**: Aggressive caching strategy
3. **Database Indexing**: Optimize queries
4. **CDN**: For static assets
5. **Connection Pooling**: Reuse connections

## Summary

All these platforms follow similar patterns:

1. **Data Extraction**: From blockchain via RPC or indexers
2. **Data Processing**: Calculate metrics, aggregate data
3. **Storage**: Database for persistence, cache for speed
4. **API Layer**: Serve data to frontend
5. **Real-time Updates**: Polling or WebSocket

The main differences are:

- **Data Sources**: Direct RPC vs. The Graph vs. custom indexers
- **Scope**: Single protocol vs. multi-protocol
- **Features**: Basic tracking vs. advanced analytics
- **Scale**: Personal use vs. enterprise

Understanding these patterns helps in building custom LP tracking solutions.
