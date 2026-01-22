import pandas as pd

def remove_symbol_from_name(row):
    symbol = row['symbol']
    name = row['name']
    if name.startswith(symbol):
        return name[len(symbol):].strip()
    return name

def clean_circulating_supply(record) -> float:
    if type(record) == float:
        return record
    elif type(record) == str:
        record_split = record.split(' ')
        return float(record_split[0].replace(',', ''))
    else:
        print(f"unknown circulating supply type: {type(record)}.")
        raise ValueError
    
def clean_price(record) -> float:
    return clean_market_cap(record)

def clean_volume_24h(record) -> float:
    return clean_market_cap(record)

def clean_market_cap(record) -> float:
    if type(record) == float:
        return record
    elif type(record) == str:
        if record == "--":
            return None
        else:
            return float(record.replace('$', '', ).replace(',', ''))
    else:
        print(f"unknown market cap type: {type(record)}.")
        raise ValueError
    
def clean_symbol(record) -> str:
    return str(record)

def process_df(df: pd.DataFrame, max_top_num: int = 200, num_columns: int = 7) -> pd.DataFrame:
    df_cleaned = df.iloc[0:max_top_num, 0:num_columns].copy()
    df_cleaned = df_cleaned.rename({"Rank": "rank", "Name": "name", "Symbol": "symbol", "Market Cap": "market_cap",
                                    "Price": "price", "Circulating Supply": "circulating_supply",
                                    "volume (24h)": "volume_24h"}, axis=1)
    df_cleaned = df_cleaned.drop("rank", axis=1)

    # create new rank
    df_cleaned = df_cleaned.reset_index()
    df_cleaned = df_cleaned.rename({"index": "rank"}, axis=1)
    df_cleaned["rank"] += 1

    # process columns
    df_cleaned['symbol'] = df_cleaned['symbol'].apply(lambda x: clean_symbol(x) if not None else None)
    df_cleaned['market_cap'] = df_cleaned['market_cap'].apply(lambda x: clean_market_cap(x) if x is not None else None)
    df_cleaned['price'] = df_cleaned['price'].apply(lambda x: clean_price(x) if x is not None else None)
    df_cleaned['circulating_supply'] = df_cleaned['circulating_supply'].apply(
        lambda x: clean_circulating_supply(x) if x is not None else None)
    df_cleaned['volume_24h'] = df_cleaned['volume_24h'].apply(lambda x: clean_volume_24h(x) if x is not None else None)
    df_cleaned['name'] = df_cleaned.apply(remove_symbol_from_name, axis=1)

    return df_cleaned

symbols_to_remove = ['BUSD', 'CCXX', 'DAI', 'EURC', 'EURS', 'FDUSD', 'FEI', 
                     'FRAX', 'GUSD', 'HUSD', 'INNBCL', 'JUL', 'KRT', 'LUNC', 
                     'MOF', 'PAX', 'PAXG', 'PYUSD', 'QC', 'RLUSD', 'SUSD', 'TAGZ5', 
                     'TUSD', 'USD1', 'USDB', 'USDC', 'USDD', 'USDJ', 'USDK', 'USDN', 
                     'USDP', 'USDT', 'USDX', 'USDe', 'UST', 'WTRX', 'XAUT', 'XAUt',
                    'ZKJ', 'stETH']