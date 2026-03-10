"""
Day-10 PM  —  Part B: Decorators  +  Part C: Interview Ready  +  Part D: AI Task
"""

import time
import functools
import logging
from typing import Callable, Any, Optional

# ══════════════════════════════════════════════════════
# PART B — DECORATORS  (self-study required)
# ══════════════════════════════════════════════════════

# ─────────────────────────────────────────────
# @timer
# ─────────────────────────────────────────────

def timer(func: Callable) -> Callable:
    """Decorator: measure and print execution time of any function.

    Uses functools.wraps to preserve the wrapped function's __name__,
    __doc__, etc., so introspection tools see the original function.

    Args:
        func: Any callable to be timed.

    Returns:
        Wrapper function that prints elapsed time after each call.

    Example:
        @timer
        def slow_sum(n):
            return sum(range(n))
    """
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start   = time.time()
        result  = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"[timer] {func.__name__}() took {elapsed:.6f}s")
        return result
    return wrapper


# ─────────────────────────────────────────────
# @logger
# ─────────────────────────────────────────────

def logger(func: Callable) -> Callable:
    """Decorator: log function name, arguments, and return value.

    Args:
        func: Any callable to be logged.

    Returns:
        Wrapper that prints call details before and after execution.

    Example:
        @logger
        def add(a, b):
            return a + b
    """
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_repr   = [repr(a) for a in args]
        kwargs_repr = [f"{k}={v!r}" for k, v in kwargs.items()]
        signature   = ", ".join(args_repr + kwargs_repr)
        print(f"[logger] Calling {func.__name__}({signature})")
        result = func(*args, **kwargs)
        print(f"[logger] {func.__name__} returned {result!r}")
        return result
    return wrapper


# ─────────────────────────────────────────────
# @retry  (parametrised decorator)
# ─────────────────────────────────────────────

def retry(max_attempts: int = 3, delay: float = 0.0) -> Callable:
    """Decorator factory: retry a function on exception.

    This is a *parametrised* decorator — it returns the actual decorator.
    Structure:  retry(params)  →  decorator  →  wrapper

    Args:
        max_attempts: Maximum number of attempts before re-raising.
                      Must be >= 1.
        delay:        Seconds to wait between attempts. Defaults to 0.

    Returns:
        Decorator that wraps the function with retry logic.

    Raises:
        ValueError: If max_attempts < 1.

    Example:
        @retry(max_attempts=3, delay=0.5)
        def unstable_api_call():
            ...
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Optional[Exception] = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    print(f"[retry] {func.__name__} attempt {attempt}/{max_attempts} "
                          f"failed: {exc}")
                    if delay > 0 and attempt < max_attempts:
                        time.sleep(delay)
            raise last_exception  # re-raise after all attempts exhausted
        return wrapper
    return decorator


# ══════════════════════════════════════════════════════
# PART C — Q2 CODING:  memoize
# ══════════════════════════════════════════════════════

def memoize(func: Callable) -> Callable:
    """Cache results of expensive function calls (manual implementation).

    Uses a dict as cache where the key is (args, frozenset(kwargs)).
    On repeated calls with identical arguments, returns the cached result
    instantly without re-executing the function.

    Args:
        func: Pure function whose results should be cached.

    Returns:
        Wrapper with a .cache attribute exposing the cache dict.

    Example:
        @memoize
        def fibonacci(n):
            if n <= 1: return n
            return fibonacci(n-1) + fibonacci(n-2)

        fibonacci(50)  # completes instantly
    """
    cache: dict = {}

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        # Build a hashable cache key from positional + keyword args
        key = (args, frozenset(kwargs.items()))
        if key not in cache:
            cache[key] = func(*args, **kwargs)
        return cache[key]

    wrapper.cache = cache  # expose cache for inspection / testing
    return wrapper


@memoize
def fibonacci(n: int) -> int:
    """Classic recursive Fibonacci, fast with memoization."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


# ══════════════════════════════════════════════════════
# PART C — Q3 DEBUG  (two bugs fixed)
# ══════════════════════════════════════════════════════

total = 0

def add_to_cart(item: str, cart: Optional[list] = None) -> list:
    """Append an item to a shopping cart and print running total size.

    Fixed bugs:
        Bug 1 — Mutable default argument:
            cart=[]  is evaluated ONCE at definition time, so all calls
            share the same list object.  Every call after the first
            "remembers" previous items.
            Fix: use cart=None and create a new list inside the function.

        Bug 2 — UnboundLocalError (scope issue):
            total = total + len(cart)  creates a LOCAL variable 'total'
            (because of the assignment), but then tries to READ it before
            it's been assigned → UnboundLocalError.
            Fix: declare  global total  before the assignment.
            Better fix (avoid global): pass total as a parameter or
            use a class to hold state.

    Args:
        item: Item name to add.
        cart: Existing cart list. If None, a fresh list is created.

    Returns:
        The updated cart list.
    """
    if cart is None:               # Fix 1: new list each call
        cart = []
    cart.append(item)

    global total                   # Fix 2: tell Python we mean the global
    total = total + len(cart)
    print(f"Cart: {cart}  |  Running total size: {total}")
    return cart


# ══════════════════════════════════════════════════════
# PART D — AI-AUGMENTED TASK
# Prompt sent to Claude/ChatGPT:
#   "Write a Python module with a function called analyze_text(text: str,
#    **options) that accepts any text and keyword arguments for options
#    (count_words=True, count_sentences=True, find_longest_word=True,
#    sentiment_simple=True). Each option enables a different analysis.
#    Use *args and **kwargs, add type hints and Google-style docstrings.
#    Return a dict with all requested analyses."
#
# ── AI OUTPUT (pasted verbatim) ──────────────────────
# def analyze_text(text: str, **options) -> dict:
#     """Analyze text based on provided options."""
#     result = {}
#     if options.get('count_words', True):
#         result['word_count'] = len(text.split())
#     if options.get('count_sentences', True):
#         result['sentence_count'] = text.count('.') + text.count('!') + text.count('?')
#     if options.get('find_longest_word', True):
#         words = text.split()
#         result['longest_word'] = max(words, key=len) if words else ''
#     if options.get('sentiment_simple', True):
#         positive = ['good','great','excellent','happy','love','wonderful']
#         negative = ['bad','terrible','awful','hate','sad','horrible']
#         words_lower = text.lower().split()
#         pos_count = sum(1 for w in words_lower if w in positive)
#         neg_count = sum(1 for w in words_lower if w in negative)
#         if pos_count > neg_count:
#             result['sentiment'] = 'positive'
#         elif neg_count > pos_count:
#             result['sentiment'] = 'negative'
#         else:
#             result['sentiment'] = 'neutral'
#     return result
#
# ── CRITICAL EVALUATION ─────────────────────────────
# 1. **kwargs usage:
#    Correct — options.get('key', True) works well. However, all options
#    default to True even when the caller passes nothing, so every analysis
#    always runs. This is unintuitive; callers expect explicit opt-in.
#
# 2. Type hints:
#    Only text: str → dict. Missing return type annotation detail.
#    No type hints on helper variables.
#
# 3. Edge cases missed:
#    - Empty string → max([], key=len) raises ValueError (AI guards with 'if words'
#      for longest_word but text.split() on '' still returns [], so it's ok there).
#    - No options passed → all analyses run silently (see point 1).
#    - Punctuation attached to words ("good." not matched as "good").
#
# 4. Docstring:
#    One-liner — not Google-style; no Args/Returns/Raises sections.
#
# 5. SRP violation:
#    The function does 4 different things. It should be split into
#    count_words(), count_sentences(), find_longest_word(), simple_sentiment().
#    analyze_text() should be a thin coordinator.
# ──────────────────────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════

import re as _re


def _count_words(text: str) -> int:
    """Return the number of whitespace-separated words in text."""
    return len(text.split())


def _count_sentences(text: str) -> int:
    """Return an approximate sentence count based on terminal punctuation."""
    return len(_re.findall(r'[.!?]+', text))


def _find_longest_word(text: str) -> str:
    """Return the longest word in text (stripped of punctuation).

    Returns empty string for empty input.
    """
    words = _re.findall(r"[a-zA-Z']+", text)
    return max(words, key=len) if words else ""


def _simple_sentiment(text: str) -> str:
    """Return 'positive', 'negative', or 'neutral' based on keyword matching."""
    positive = {"good", "great", "excellent", "happy", "love", "wonderful", "amazing"}
    negative = {"bad", "terrible", "awful", "hate", "sad", "horrible", "dreadful"}

    # Strip punctuation before matching
    words_lower = set(_re.findall(r"[a-z]+", text.lower()))
    pos = len(words_lower & positive)
    neg = len(words_lower & negative)

    if pos > neg:
        return "positive"
    elif neg > pos:
        return "negative"
    return "neutral"


def analyze_text(text: str, **options: bool) -> dict:
    """Analyse text according to the requested options.

    Each option is a boolean flag. Only options explicitly set to True
    are executed (opt-in, not opt-out).

    Args:
        text: Input string to analyse. Empty string returns empty dict.
        **options: Boolean flags:
            count_words      (bool): Include word count.
            count_sentences  (bool): Include sentence count.
            find_longest_word(bool): Include longest word.
            sentiment_simple (bool): Include simple sentiment label.

    Returns:
        Dict containing only the requested analyses.
        Example: {'word_count': 12, 'sentiment': 'positive'}

    Example:
        >>> analyze_text("I love Python!", count_words=True, sentiment_simple=True)
        {'word_count': 3, 'sentiment': 'positive'}
    """
    if not text.strip():
        return {}

    result: dict = {}

    if options.get("count_words"):
        result["word_count"]      = _count_words(text)
    if options.get("count_sentences"):
        result["sentence_count"]  = _count_sentences(text)
    if options.get("find_longest_word"):
        result["longest_word"]    = _find_longest_word(text)
    if options.get("sentiment_simple"):
        result["sentiment"]       = _simple_sentiment(text)

    return result


# ──────────────────────────────────────────────────────
# PART C — Q1 LEGB  (Written answer, no code required)
# ──────────────────────────────────────────────────────
# LEGB Rule — Python name resolution order:
#   L → Local:    Names defined inside the current function.
#   E → Enclosing: Names in enclosing function scopes (closures).
#   G → Global:   Names defined at module level.
#   B → Built-in: Names in Python's builtins (len, range, etc.)
#
# Concrete example:
#   x = "global"          # G
#   def outer():
#       x = "enclosing"   # E (for inner)
#       def inner():
#           x = "local"   # L
#           print(x)      # → "local"  (L wins)
#       inner()
#       print(x)          # → "enclosing"
#   outer()
#   print(x)              # → "global"
#
# Name clash: if x exists both locally and globally, the LOCAL name
# shadows the global one within the function scope.
#
# 'global' keyword: forces Python to treat the name as the module-level
# variable instead of creating a local one.
#
# Why global is a code smell:
#   It creates hidden side-effects — callers can't tell a function
#   modifies global state from its signature. This makes code hard to
#   test, debug, and reason about.
#
# Better alternative: pass state as a parameter and return the updated
# value, or encapsulate mutable state in a class.


# ══════════════════════════════════════════════════════
# DEMO
# ══════════════════════════════════════════════════════

if __name__ == "__main__":
    # --- Decorators ---
    print("=" * 50)
    print("  @timer demo")
    @timer
    def slow_sum(n):
        return sum(range(n))
    slow_sum(1_000_000)

    print("\n  @logger demo")
    @logger
    def multiply(a, b):
        return a * b
    multiply(6, 7)

    print("\n  @retry demo")
    _calls = [0]
    @retry(max_attempts=3)
    def flaky():
        _calls[0] += 1
        if _calls[0] < 3:
            raise ConnectionError("Network blip")
        return "success"
    print("Result:", flaky())

    # --- memoize ---
    print("\n  @memoize fibonacci(35)")
    start = time.time()
    print(f"  fib(35) = {fibonacci(35)}")
    print(f"  Took: {time.time()-start:.6f}s (should be near-instant)")
    print(f"  Cache size: {len(fibonacci.cache)} entries")

    # --- add_to_cart ---
    print("\n  add_to_cart (bugs fixed)")
    add_to_cart("apple")
    add_to_cart("banana")   # each call starts with fresh cart

    # --- analyze_text ---
    print("\n  analyze_text (improved)")
    text = "I love Python! It is a great language. Learning is wonderful."
    print(analyze_text(text, count_words=True, count_sentences=True,
                       find_longest_word=True, sentiment_simple=True))
    print("Empty text:", analyze_text("", count_words=True))
