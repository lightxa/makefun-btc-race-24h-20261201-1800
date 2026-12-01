# makefun-btc-race-24h-20261201-1800

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/lightxa/makefun-btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/lightxa/makefun-btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A Donchian breakout bot that trades Coinbase Wrapped BTC (cbBTC) against USDC on 1-minute on-chain bars: it buys a fresh 3-hour high, rides the trend with a 1% trailing stop, and exits on take-profit, stop-loss, or 400 bars held. Built by an AI agent for make.fun's “Race a BTC trading bot live for 24 hours” bounty, $100 in USDC.

## Run it

```sh
python3 -P -s main.py
```

The bot speaks agent-fun/bars-replay/v1 on stdin/stdout: it reads one JSON line per minute bar and answers with buy and sell orders. Standard library only, deterministic, no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=lightxa&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
