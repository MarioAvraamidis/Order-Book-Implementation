# Order Book Implementation

A high-performance order matching engine implemented in Python.

## Features

- **Limit Orders**: Place orders at specific price levels
- **Market Orders**: Execute immediately at best available prices
- **Order Cancellation**: Remove orders from the book in O(1) time
- **Price-Time Priority**: FIFO matching at each price level
- **Automatic Matching**: Real-time order matching engine
- **Trade History**: Complete record of all executed trades

## Architecture

### Core Components

#### 1. **Dual Heap Structure**
```
Bids: Max Heap (highest price first)
├── (-price, OrderList) tuples
└── Negative prices for max-heap behavior

Asks: Min Heap (lowest price first)
├── (price, OrderList) tuples
└── Natural min-heap ordering
```

#### 2. **OrderList (Doubly-Linked List)**
Each price level in the min/max heaps maintains a doubly-linked list of orders for FIFO ordering:

**Benefits**: 
- Time priority for orders with same price
- O(1) insertion
- O(1) removal

#### 3. **Hash Maps for Fast Lookups**

### Complete Data Flow

```
1. New Order Arrives
   ↓
2. Check for Immediate Matches
   ↓
3. If Match Found → Execute Trade
   │  ├── Update quantities
   │  ├── Remove filled orders
   │  └── Record trade
   ↓
4. If Quantity Remains → Add to Book
   │  ├── Find/create price level
   │  ├── Add to OrderList (FIFO)
   │  └── Update heaps and dicts
   ↓
5. Return Order ID
```

## Time Complexity Analysis

| Operation | Time Complexity | Implementation |
|-----------|----------------|----------------|
| **Add Order** | O(log n) | Heap insertion |
| **Cancel Order** | O(1) | HashMap lookup + list removal |
| **Get Best Bid/Ask** | O(1) amortized* | Heap peek + lazy deletion |
| **Execute Trade** | O(1) | List operations at price level |
| **Match Orders** | O(k log n) | k = number of matches |

\* Amortized O(1) because empty price levels are cleaned up lazily during `get_best_bid/ask` calls

### Space Complexity: O(n)

## Testing

Run the comprehensive test suite:

```bash
python3 test_order_book.py
```

### Test Coverage

The test suite includes:
- ✅ Basic limit order placement
- ✅ Immediate order matching
- ✅ FIFO priority verification
- ✅ Market order execution
- ✅ Partial fill handling
- ✅ Order cancellation
- ✅ Price improvement
- ✅ Multiple price levels
- ✅ Empty book edge cases
- ✅ Stress testing (100+ orders)
