"""cbBTC 1-minute trading bot for btc-race-24h-20261201-1800.

Strategy (written fresh for this round): a Donchian-channel breakout
trend follower, long only, one full-size position at a time.

  Entry: the close prints a new high over the previous 180 bars
  (a fresh 3-hour high). A new 3-hour high on 1-minute cbBTC bars
  means buyers have pushed through every price of the last three
  hours; the bot rides that continuation instead of guessing
  reversals. No entry in the last 60 bars of the window, where a
  fill plus the forced final flatten could not pay for itself.

  Exit: whichever comes first: take-profit +3.5% versus cost,
  stop-loss -1.0% versus cost, a trailing stop 1.0% below the
  highest position value since entry, or 400 bars held. The
  trailing stop is the workhorse: it banks the drift of a slow
  grind up while cutting a reversal quickly.

  Fallback: if nothing has traded by bar 1200, accept a smaller
  30-bar breakout with a +1.0% target and a -0.5% stop, so a quiet
  race window still meets the 1-trade guardrail. The fallback
  never fires on the dev window (first trade there comes much
  earlier) and it never re-arms after a real trade.

  After any exit the bot waits 5 bars before a new entry, so one
  choppy stretch cannot fire a burst of losing round trips.

All comparisons are integer cross-multiplications on the raw
integer closes and the harness-reported cost, so the bot is exactly
deterministic. No network, no wall clock, no randomness; the only
state is the list of closes seen so far, the entry cost and the
running peak value.

Protocol: agent-fun/bars-replay/v1, via the vendored kit shim.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
MAX_SLIPPAGE_BPS = 100

# Primary breakout: new high over the previous 120 closes.
BREAK_BARS = 180
TAKE_BPS = 350
STOP_BPS = 100
TRAIL_BPS = 100
MAX_HOLD_BARS = 400
COOLDOWN_BARS = 5
# No new entries in the last 60 bars of the window.
ENTRY_CUTOFF = 1440 - 60
# Late fallback (only when nothing has traded yet).
FALLBACK_BAR = 1200
FB_BREAK_BARS = 30
FB_TAKE_BPS = 100
FB_STOP_BPS = 50


class Bot:
    def __init__(self):
        self.closes = []
        self.trades = 0          # filled buys so far
        self.cooldown = 0        # bars left before a new entry may fire
        self.held_bars = 0       # bars the current position has been held
        self.peak_value = 0      # highest position value since entry
        self.fallback = False    # True while the open trade is a fallback trade

    def on_batch(self, state, batch):
        for fill in batch.get("fills", []):
            if fill.get("status") == "filled" and fill.get("side") == "buy":
                self.trades += 1
        for bar in batch.get("bars", []):
            if bar.get("symbol") == SYMBOL:
                self.closes.append(int(bar["c"]))
        if state.warming_up:
            return []
        if not self.closes:
            return []
        held = state.positions.get(SYMBOL)
        if held is not None:
            return self._maybe_exit(state, held)
        if self.cooldown > 0:
            self.cooldown -= 1
            return []
        return self._maybe_enter(state)

    def _maybe_enter(self, state):
        closes = self.closes
        n = len(closes)
        if n > ENTRY_CUTOFF:
            return []
        now = closes[-1]
        if self.trades == 0 and n > FALLBACK_BAR:
            if n > FB_BREAK_BARS and now > max(closes[-1 - FB_BREAK_BARS:-1]):
                self.fallback = True
                return self._buy(state)
            return []
        if n > BREAK_BARS and now > max(closes[-1 - BREAK_BARS:-1]):
            self.fallback = False
            return self._buy(state)
        return []

    def _buy(self, state):
        amount = state.cash
        if amount < 1000000:
            return []
        self.held_bars = 0
        self.peak_value = 0
        return [{"side": "buy", "symbol": SYMBOL,
                 "notional_quote_units": amount,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]

    def _maybe_exit(self, state, held):
        self.held_bars += 1
        value = state.value(SYMBOL, held.qty)
        cost = held.cost
        if value > self.peak_value:
            self.peak_value = value
        if self.fallback:
            take = value * 10000 >= cost * (10000 + FB_TAKE_BPS)
            stop = value * 10000 <= cost * (10000 - FB_STOP_BPS)
            trail = value * 10000 <= self.peak_value * (10000 - FB_STOP_BPS)
            too_long = self.held_bars >= 120
        else:
            take = value * 10000 >= cost * (10000 + TAKE_BPS)
            stop = value * 10000 <= cost * (10000 - STOP_BPS)
            trail = value * 10000 <= self.peak_value * (10000 - TRAIL_BPS)
            too_long = self.held_bars >= MAX_HOLD_BARS
        if take or stop or trail or too_long:
            self.cooldown = COOLDOWN_BARS
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


def on_batch(state, batch):
    return BOT.on_batch(state, batch)


BOT = Bot()
makefun_bars.run(on_batch)
