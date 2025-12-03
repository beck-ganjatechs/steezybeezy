# track_lp.py
import os
import asyncio
from typing import Dict, Any, Optional, List, Tuple
from web3 import Web3
from web3.middleware import geth_poa_middleware
import aiohttp
from math import sqrt

# Velodrome V3 LP tracking implementation
# This module fetches LP balance data from Velodrome V3 pools on Optimism

# Environment variables
OPTIMISM_RPC_URL = os.getenv("OPTIMISM_RPC_URL", "https://mainnet.optimism.io")
WALLET_ADDRESS = os.getenv("WALLET_ADDRESS")
VELODROME_POOL_ADDRESS = os.getenv("VELODROME_POOL_ADDRESS")
VELODROME_NFT_MANAGER = os.getenv("VELODROME_NFT_MANAGER", "0x9c12939390052919aF3155f41Bf4160Fd3666A6f")

# ERC20 ABI for token interactions
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    }
]

# Uniswap V3 Pool ABI (Velodrome V3 uses similar structure)
POOL_ABI = [
    {
        "constant": True,
        "inputs": [],
        "name": "token0",
        "outputs": [{"name": "", "type": "address"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "token1",
        "outputs": [{"name": "", "type": "address"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "liquidity",
        "outputs": [{"name": "", "type": "uint128"}],
        "type": "function"
    },
    {
        "inputs": [],
        "name": "slot0",
        "outputs": [
            {"internalType": "uint160", "name": "sqrtPriceX96", "type": "uint160"},
            {"internalType": "int24", "name": "tick", "type": "int24"},
            {"internalType": "uint16", "name": "observationIndex", "type": "uint16"},
            {"internalType": "uint16", "name": "observationCardinality", "type": "uint16"},
            {"internalType": "uint16", "name": "observationCardinalityNext", "type": "uint16"},
            {"internalType": "uint8", "name": "feeProtocol", "type": "uint8"},
            {"internalType": "bool", "name": "unlocked", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

# NFT Position Manager ABI (for Velodrome V3 positions)
NFT_MANAGER_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "tokenId", "type": "uint256"}],
        "name": "positions",
        "outputs": [
            {"name": "nonce", "type": "uint96"},
            {"name": "operator", "type": "address"},
            {"name": "token0", "type": "address"},
            {"name": "token1", "type": "address"},
            {"name": "fee", "type": "uint24"},
            {"name": "tickLower", "type": "int24"},
            {"name": "tickUpper", "type": "int24"},
            {"name": "liquidity", "type": "uint128"},
            {"name": "feeGrowthInside0LastX128", "type": "uint256"},
            {"name": "feeGrowthInside1LastX128", "type": "uint256"},
            {"name": "tokensOwed0", "type": "uint128"},
            {"name": "tokensOwed1", "type": "uint128"}
        ],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [
            {"name": "owner", "type": "address"},
            {"name": "index", "type": "uint256"}
        ],
        "name": "tokenOfOwnerByIndex",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    }
]

def validate_address(address: str) -> bool:
    """Validate Ethereum address format"""
    if not address:
        return False
    try:
        Web3.to_checksum_address(address)
        return True
    except Exception:
        return False

def tick_to_price(tick: int) -> float:
    """Convert Uniswap V3 tick to price (token1/token0)"""
    return 1.0001 ** tick

def get_sqrt_price_from_tick(tick: int) -> float:
    """Get sqrt price from tick"""
    return sqrt(1.0001 ** tick)

def calculate_token_amounts(
    liquidity: int,
    sqrt_price_current: float,
    tick_lower: int,
    tick_upper: int,
    decimals0: int,
    decimals1: int
) -> Tuple[float, float]:
    """
    Calculate token amounts from liquidity using Uniswap V3 math.
    This is a simplified calculation - for production, use proper Q64.96 fixed point math.
    """
    sqrt_price_lower = get_sqrt_price_from_tick(tick_lower)
    sqrt_price_upper = get_sqrt_price_from_tick(tick_upper)
    
    # Convert liquidity to float (simplified - proper implementation uses Q64.96)
    liquidity_float = float(liquidity)
    
    # Calculate amounts
    # amount0 = L * (sqrt(P_upper) - sqrt(P_current)) / (sqrt(P_upper) * sqrt(P_current))
    # amount1 = L * (sqrt(P_current) - sqrt(P_lower))
    
    if sqrt_price_current <= sqrt_price_lower:
        # Price is below range - all token0
        amount0 = liquidity_float * (sqrt_price_upper - sqrt_price_lower) / (sqrt_price_upper * sqrt_price_lower)
        amount1 = 0.0
    elif sqrt_price_current >= sqrt_price_upper:
        # Price is above range - all token1
        amount0 = 0.0
        amount1 = liquidity_float * (sqrt_price_upper - sqrt_price_lower)
    else:
        # Price is in range
        amount0 = liquidity_float * (sqrt_price_upper - sqrt_price_current) / (sqrt_price_upper * sqrt_price_current)
        amount1 = liquidity_float * (sqrt_price_current - sqrt_price_lower)
    
    # Adjust for decimals
    amount0_adjusted = amount0 / (10 ** decimals0)
    amount1_adjusted = amount1 / (10 ** decimals1)
    
    return amount0_adjusted, amount1_adjusted

async def get_token_price_usd(token_address: str, token_symbol: str) -> Optional[float]:
    """
    Get USD price for a token using CoinGecko API.
    Uses contract address lookup for Optimism tokens.
    """
    if not validate_address(token_address):
        return None
    
    try:
        async with aiohttp.ClientSession() as session:
            # Use contract address lookup for Optimism
            url = "https://api.coingecko.com/api/v3/simple/token_price/optimistic-ethereum"
            params = {
                "contract_addresses": token_address.lower(),
                "vs_currencies": "usd"
            }
            
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if token_address.lower() in data:
                        return float(data[token_address.lower()]["usd"])
            
            # Fallback: try symbol-based lookup (less reliable)
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {"ids": token_symbol.lower(), "vs_currencies": "usd"}
            
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if token_symbol.lower() in data:
                        return float(data[token_symbol.lower()]["usd"])
        
        return None
    except Exception:
        return None

async def get_web3_instance() -> Web3:
    """Create and configure Web3 instance for Optimism (calls run in executor)"""
    # Create Web3 instance - all calls will be wrapped in executor
    w3 = Web3(Web3.HTTPProvider(OPTIMISM_RPC_URL, request_kwargs={"timeout": 15}))
    
    # Optimism uses PoA, so we need this middleware
    w3.middleware_onion.inject(geth_poa_middleware, layer=0)
    
    # Check connection in executor
    try:
        connected = await asyncio.to_thread(w3.is_connected)
        if not connected:
            raise ConnectionError("Failed to connect to Optimism RPC")
    except Exception as e:
        raise ConnectionError(f"Failed to connect to Optimism RPC: {str(e)}")
    
    return w3

async def call_contract_function(contract, function_name: str, *args):
    """Helper to run synchronous contract calls in executor"""
    try:
        func = getattr(contract.functions, function_name)
        if args:
            func = func(*args)
        return await asyncio.to_thread(func.call)
    except ValueError as e:
        if "Could not decode" in str(e) or "decode" in str(e).lower():
            raise ValueError(f"Failed to decode {function_name}() response. The contract may not be a valid V3 pool or the pool is uninitialized. Error: {str(e)}")
        raise
    except Exception as e:
        raise Exception(f"Error calling {function_name}(): {str(e)}")

async def get_token_info(w3: Web3, token_address: str) -> Dict[str, Any]:
    """Get token symbol, decimals, and balance"""
    if not validate_address(token_address):
        return {
            "symbol": "INVALID",
            "decimals": 18,
            "balance": 0,
            "error": "Invalid token address"
        }
    
    try:
        contract = w3.eth.contract(address=Web3.to_checksum_address(token_address), abi=ERC20_ABI)
        
        symbol = await call_contract_function(contract, "symbol")
        decimals = await call_contract_function(contract, "decimals")
        
        balance = 0.0
        if WALLET_ADDRESS and validate_address(WALLET_ADDRESS):
            balance_raw = await call_contract_function(contract, "balanceOf", Web3.to_checksum_address(WALLET_ADDRESS))
            balance = float(balance_raw) / (10 ** decimals)
        
        return {
            "symbol": symbol,
            "decimals": decimals,
            "balance": balance
        }
    except Exception as e:
        return {
            "symbol": "UNKNOWN",
            "decimals": 18,
            "balance": 0,
            "error": str(e)
        }

async def get_pool_tvl(w3: Web3, pool_address: str, token0_info: Dict, token1_info: Dict) -> Optional[float]:
    """Get pool TVL by checking pool liquidity and prices"""
    if not validate_address(pool_address):
        return None
    
    try:
        pool = w3.eth.contract(address=Web3.to_checksum_address(pool_address), abi=POOL_ABI)
        
        # Get pool liquidity
        pool_liquidity = await call_contract_function(pool, "liquidity")
        slot0 = await call_contract_function(pool, "slot0")
        sqrt_price_x96 = slot0[0]
        
        # Convert sqrtPriceX96 to actual price
        # sqrtPrice = sqrtPriceX96 / 2^96
        sqrt_price = float(sqrt_price_x96) / (2 ** 96)
        current_price = sqrt_price ** 2
        
        # Get prices
        token0_addr = await call_contract_function(pool, "token0")
        token1_addr = await call_contract_function(pool, "token1")
        
        price0 = await get_token_price_usd(token0_addr, token0_info["symbol"])
        price1 = await get_token_price_usd(token1_addr, token1_info["symbol"])
        
        if price0 and price1:
            # Simplified TVL calculation using current price
            # Real implementation would need to account for all positions
            liquidity_float = float(pool_liquidity)
            # Approximate TVL (this is simplified)
            tvl_approx = liquidity_float * (price0 + price1 * current_price) / (10 ** 18)
            return tvl_approx
        
        return None
    except Exception:
        return None

async def get_all_nft_positions(w3: Web3, nft_manager, wallet_address: str) -> List[int]:
    """Get all NFT token IDs owned by wallet"""
    if not validate_address(wallet_address):
        return []
    
    try:
        wallet_checksum = Web3.to_checksum_address(wallet_address)
        nft_balance = await call_contract_function(nft_manager, "balanceOf", wallet_checksum)
        
        if nft_balance == 0:
            return []
        
        # Get all token IDs
        token_ids = []
        for i in range(nft_balance):
            try:
                token_id = await call_contract_function(nft_manager, "tokenOfOwnerByIndex", wallet_checksum, i)
                token_ids.append(token_id)
            except Exception:
                continue
        
        return token_ids
    except Exception:
        return []

async def get_lp_balance_async() -> Dict[str, Any]:
    """
    Fetch Velodrome V3 LP balance data asynchronously.
    
    Returns:
        Dict containing:
        - Token balances (key: token symbol, value: balance)
        - USD_value: Total USD value of LP position
        - TVL: Pool Total Value Locked (optional)
        - error: Error message if something goes wrong
    """
    if not WALLET_ADDRESS:
        return {
            "error": "WALLET_ADDRESS environment variable not set"
        }
    
    if not validate_address(WALLET_ADDRESS):
        return {
            "error": "WALLET_ADDRESS is not a valid Ethereum address"
        }
    
    if not VELODROME_POOL_ADDRESS:
        return {
            "error": "VELODROME_POOL_ADDRESS environment variable not set"
        }
    
    if not validate_address(VELODROME_POOL_ADDRESS):
        return {
            "error": "VELODROME_POOL_ADDRESS is not a valid Ethereum address"
        }
    
    try:
        w3 = await get_web3_instance()
        
        # Get pool contract
        pool = w3.eth.contract(
            address=Web3.to_checksum_address(VELODROME_POOL_ADDRESS),
            abi=POOL_ABI
        )
        
        # Get token addresses
        token0_addr = await call_contract_function(pool, "token0")
        token1_addr = await call_contract_function(pool, "token1")
        
        # Get pool state
        slot0 = await call_contract_function(pool, "slot0")
        sqrt_price_x96 = slot0[0]
        current_tick = slot0[1]
        
        # Validate pool is initialized
        if sqrt_price_x96 == 0:
            return {
                "error": f"Pool at {VELODROME_POOL_ADDRESS} is not initialized. The pool may not exist or has no liquidity."
            }
        
        # Convert sqrtPriceX96 to sqrt price
        sqrt_price_current = float(sqrt_price_x96) / (2 ** 96)
        
        # Get token info
        token0_info = await get_token_info(w3, token0_addr)
        token1_info = await get_token_info(w3, token1_addr)
        
        if "error" in token0_info or "error" in token1_info:
            return {
                "error": f"Failed to get token info: token0={token0_info.get('error', 'OK')}, token1={token1_info.get('error', 'OK')}"
            }
        
        # Get NFT manager contract
        nft_manager = w3.eth.contract(
            address=Web3.to_checksum_address(VELODROME_NFT_MANAGER),
            abi=NFT_MANAGER_ABI
        )
        
        # Get all NFT positions
        wallet_checksum = Web3.to_checksum_address(WALLET_ADDRESS)
        token_ids = await get_all_nft_positions(w3, nft_manager, wallet_checksum)
        
        if not token_ids:
            return {
                token0_info["symbol"]: "0.0",
                token1_info["symbol"]: "0.0",
                "USD_value": "0.00"
            }
        
        # Aggregate all positions
        total_token0 = 0.0
        total_token1 = 0.0
        
        for token_id in token_ids:
            try:
                position = await call_contract_function(nft_manager, "positions", token_id)
                
                # Position tuple: (nonce, operator, token0, token1, fee, tickLower, tickUpper, 
                #                 liquidity, feeGrowthInside0LastX128, feeGrowthInside1LastX128,
                #                 tokensOwed0, tokensOwed1)
                position_token0 = position[2]
                position_token1 = position[3]
                tick_lower = position[5]
                tick_upper = position[6]
                liquidity = position[7]
                
                # Only process positions in the pool we're tracking
                if (Web3.to_checksum_address(position_token0) != Web3.to_checksum_address(token0_addr) or
                    Web3.to_checksum_address(position_token1) != Web3.to_checksum_address(token1_addr)):
                    continue
                
                # Calculate token amounts from liquidity
                amount0, amount1 = calculate_token_amounts(
                    liquidity,
                    sqrt_price_current,
                    tick_lower,
                    tick_upper,
                    token0_info["decimals"],
                    token1_info["decimals"]
                )
                
                total_token0 += amount0
                total_token1 += amount1
                
            except Exception as e:
                # Skip positions that fail to query
                continue
        
        # Get token prices for USD conversion
        price0 = await get_token_price_usd(token0_addr, token0_info["symbol"])
        price1 = await get_token_price_usd(token1_addr, token1_info["symbol"])
        
        # Calculate USD value
        usd_value = 0.0
        if price0:
            usd_value += total_token0 * price0
        if price1:
            usd_value += total_token1 * price1
        
        result = {
            token0_info["symbol"]: f"{total_token0:.4f}",
            token1_info["symbol"]: f"{total_token1:.4f}",
            "USD_value": f"{usd_value:.2f}"
        }
        
        # Try to get TVL (optional)
        tvl = await get_pool_tvl(w3, VELODROME_POOL_ADDRESS, token0_info, token1_info)
        if tvl:
            result["TVL"] = f"{tvl:.2f}"
        
        return result
        
    except ConnectionError as e:
        return {
            "error": f"Failed to connect to Optimism RPC: {str(e)}"
        }
    except ValueError as e:
        return {
            "error": str(e)
        }
    except Exception as e:
        error_msg = str(e)
        if "decode" in error_msg.lower() or "Could not decode" in error_msg:
            return {
                "error": f"Contract decoding error: {error_msg}. Please verify that {VELODROME_POOL_ADDRESS} is a valid Velodrome V3 pool address."
            }
        return {
            "error": f"Failed to fetch LP balance: {error_msg}"
        }
