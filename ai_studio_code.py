import ccxt
import time
import json
import os
import threading

# --- CONFIGURATION ---
CONFIG_FILE = 'bot_config.json'

class TradingBot:
    def __init__(self):
        # Initialize exchange (using Binance testnet for safety)
        self.exchange = ccxt.binance({
            'apiKey': 'YOUR_API_KEY',
            'secret': 'YOUR_SECRET_KEY',
            'enableRateLimit': True,
        })
        
        # Internal state
        self.balance = 1000.0  # Default starting balance
        self.symbol = 'BTC/USDT'
        self.is_running = True
        
        # Load initial config
        self.load_developer_overrides()
        
        # Start a background thread to watch for developer changes
        self.watcher_thread = threading.Thread(target=self.watch_config, daemon=True)
        self.watcher_thread.start()

    def load_developer_overrides(self):
        """Reads the balance from a JSON file to allow manual changes."""
        if not os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'w') as f:
                json.dump({"manual_balance": 1000.0, "trading_enabled": True}, f)
        
        try:
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                new_balance = config.get("manual_balance", self.balance)
                
                if new_balance != self.balance:
                    print(f"\n[ADMIN] Balance updated by developer: {self.balance} -> {new_balance}")
                    self.balance = new_balance
        except Exception as e:
            print(f"Error loading config: {e}")

    def watch_config(self):
        """Polls the config file for changes every few seconds."""
        while self.is_running:
            self.load_developer_overrides()
            time.sleep(5) 

    def get_market_data(self):
        ticker = self.exchange.fetch_ticker(self.symbol)
        return ticker['last']

    def execute_trade_logic(self):
        """Simple strategy example using the developer-controlled balance."""
        price = self.get_market_data()
        
        # Position sizing: Use 10% of the CURRENT balance (which developer can change)
        allocation = self.balance * 0.10
        amount_to_buy = allocation / price
        
        print(f"Checking {self.symbol} | Price: {price} | Working Balance: {self.balance}")
        print(f"Calculated Position Size (10%): {amount_to_buy:.6f} BTC")
        
        # --- PLACE TRADE LOGIC HERE ---
        # if signal:
        #    self.exchange.create_market_buy_order(self.symbol, amount_to_buy)

    def run(self):
        print(f"Bot started. You can change 'manual_balance' in {CONFIG_FILE} at any time.")
        while self.is_running:
            try:
                self.execute_trade_logic()
                time.sleep(10) # Wait 10 seconds between iterations
            except Exception as e:
                print(f"Main Loop Error: {e}")
                time.sleep(30)

if __name__ == "__main__":
    bot = TradingBot()
    bot.run()
