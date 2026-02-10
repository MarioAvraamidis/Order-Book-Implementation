from heapQueue import CustomHeap

class Order:

    def __init__(self, id: int, isBuy: bool, isMarket: bool, qty: float, price: float = None):
        self.id = id
        self.price = price
        self.qty = qty
        self.isBuy = isBuy
        self.isMarket = isMarket
    
    def printOrder(self):
        print("id:",self.id,end="")
        if self.isBuy:
            print(" type: BUY ",end="")
        else:
            print(" type: SELL",end="")
        print(" price:",self.price,end="")
        print(" qty:",self.qty)

class Trade:
    def __init__(self, sell_order: Order, buy_order: Order, price: float, qty: float):
        self.sell_order = sell_order
        self.buy_order = buy_order
        self.price = price
        self.qty = qty
    def printTrade(self):
        print("Trade between sell_order",self.sell_order.id,"and buy order",self.buy_order.id,"price =",self.price,"qty =",self.qty)

class OrderNode:
    def __init__(self, order: Order, prev = None, next = None):
        self.order = order
        self.prev: OrderNode = prev
        self.next: OrderNode = next

class OrderList:
    def __init__(self, price: float):
        self.price = price
        self.head = OrderNode(None)
        self.tail = OrderNode(None)
        self.head.next = self.tail
        self.tail.prev = self.head
    def add(self, order: Order):
        node = OrderNode(order)
        node.prev = self.tail.prev
        node.next = self.tail
        self.tail.prev.next = node
        self.tail.prev = node
        return node
    def first(self):
        if self.isEmpty():
            return None
        return self.head.next
    def remove(self, node: OrderNode):
        node.prev.next = node.next
        node.next.prev = node.prev
    def isEmpty(self) -> bool:
        return self.head.next == self.tail
    def printList(self):
        print("Order List for price",self.price)
        first: OrderNode = self.head.next
        while first != self.tail:
            print(str(first.order.id)+"("+str(first.order.qty)+") ", end="")
            first = first.next
        print()
    def __str__(self):
        res = "Order List for price " + str(self.price) + ": "
        first: OrderNode = self.head.next
        while first != self.tail:
            res = res + str(first.order.id)+"("+str(first.order.qty)+") "
            first = first.next
        return res
    def __repr__(self):
        return self.__str__()

class OrderBook:

    def __init__(self, name: str):
        self.name = name
        self.bids = CustomHeap()        # max heapq for bids
        self.asks = CustomHeap()        # min heapq for asks
        self.orders = {}                # map each order_id with the Order object
        self.ordersHistory = {}         # save all the orders
        self.trades: list[Trade] = []   # trade history
        self.bid_price_dict = {}         # bid price -> order list dict
        self.ask_price_dict = {}         # ask price -> order list dict
        self.order_id_node_dict = {}    # order -> node dict
        self.orderCount: int = 0        # order counter

    def placeOrder(self, isBuy: bool, isMarket: bool, qty: float, price: float = None):
        self.orderCount += 1
        order_id = self.orderCount  # id = order count
        order = Order(order_id,isBuy,isMarket,qty,price)    # create the new order
        self.ordersHistory[order_id] = Order(order_id,isBuy,isMarket,qty,price) # store order details
        if order.isMarket:
            self.executeMarketOrder(order)
        else:
            self.orders[order_id] = order   # add only limit orders to orders dict
            self.placeLimitOrder(order)

    def placeLimitOrder(self, order: Order):
        self.checkTrades(order) # execute the possible trades
        if order.qty > 0:       # add the order to the corresponding heap if the remaining qty is positive
            if order.isBuy:
                heapNode = self.bid_price_dict.get(order.price)
                if not heapNode:   # add the price to the heap if not already in
                    heapNode = self.bids.insert(-order.price, OrderList(order.price))
                    self.bid_price_dict[order.price] = heapNode
            else:
                heapNode = self.ask_price_dict.get(order.price)
                if not heapNode:   # add the price to the heap if not already in
                    heapNode = self.asks.insert(order.price, OrderList(order.price))
                    self.ask_price_dict[order.price] = heapNode
            # create a node for the order, store it in the order -> node dict and update the node's remaining qty
            priceList: OrderList = heapNode.val
            self.order_id_node_dict[order.id] = priceList.add(order)

    # Given a buy/sell order, execute all the possible trades
    def checkTrades(self, order: Order):
        if order.isBuy:
            best_ask_price = self.get_best_ask()
            while best_ask_price and order.price >= best_ask_price and order.qty > 0:
                self.executeTrade(order,best_ask_price)
                best_ask_price = self.get_best_ask()
        else:
            best_bid_price = self.get_best_bid()
            while best_bid_price and order.price <= best_bid_price and order.qty > 0:
                self.executeTrade(order,best_bid_price)
                best_bid_price = self.get_best_bid()

    # Execute a trade at the given price
    # The trade order is not yet in the books
    def executeTrade(self, tradeOrder: Order, given_price: float):
        # BUY / SELL
        isBuy = tradeOrder.isBuy
        price_dict = self.ask_price_dict if isBuy else self.bid_price_dict
        heapNode = price_dict[given_price]
        orderList: OrderList = heapNode.val
        # orderList: OrderList = price_dict[given_price].val
        heap = self.asks if isBuy else self.bids
        # define best_price_node and best_price_order
        given_price_node = orderList.first()
        given_price_order = given_price_node.order
        # update quantities
        trade_qty = min(tradeOrder.qty,given_price_order.qty)
        tradeOrder.qty -= trade_qty
        given_price_order.qty -= trade_qty
        if given_price_order.qty == 0:   # remove best_price_order if fully filled 
            orderList.remove(given_price_node)
            del self.orders[given_price_order.id]
            del self.order_id_node_dict[given_price_order.id]
            # remove list from heap if it gets empty
            if orderList.isEmpty():
                heap.remove(heapNode)
                del price_dict[given_price]
        if tradeOrder.qty == 0 and not tradeOrder.isMarket: # remove (limit) tradeOrder if fully filled
            del self.orders[tradeOrder.id]
        # record trade
        sell_order = given_price_order if isBuy else tradeOrder
        buy_order = tradeOrder if isBuy else given_price_order
        self.trades.append(Trade(sell_order,buy_order,given_price,trade_qty))

    def executeMarketOrder(self, market_order: Order):
        # market BUY order
        if market_order.isBuy:
            while market_order.qty > 0:
                best_ask_price = self.get_best_ask()
                if best_ask_price is None:
                    break
                self.executeTrade(market_order,best_ask_price)    # remaining =
        # market SELL order
        else:
            while market_order.qty > 0:
                best_bid_price = self.get_best_bid()
                if best_bid_price is None:
                    break
                self.executeTrade(market_order,best_bid_price)    # remaining =
            
        if market_order.qty > 0:
            print(f"Warning: Market order {market_order.id} partially filled. "
                  f"Remaining: {market_order.qty}")
    
    def removeOrder(self, order_id):
        if order_id not in self.orders:
            return False
        order: Order = self.orders[order_id]
        orderNode = self.order_id_node_dict[order_id]               # get the order's node
        if order.isBuy:
            price_dict = self.bid_price_dict 
            heap = self.bids
        else:
            price_dict = self.ask_price_dict
            heap = self.asks
        heapNode = price_dict[order.price]
        orderList: OrderList = heapNode.val
        del self.order_id_node_dict[order_id]   # remove from order_id -> node dict
        del self.orders[order_id]               # remove from orders dict
        orderList.remove(orderNode)             # remove order's node from order list
        if orderList.isEmpty():
            heap.remove(heapNode)
            del price_dict[order.price]
        return True

    def get_best_bid(self):
        if not self.bids:
            return None
        return -self.bids.peek()[0]
    
    def get_best_ask(self):
        if not self.asks:
            return None
        return self.asks.peek()[0]
    
    def print_book(self):
        print("Order book for",self.name)
        print("Orders")
        for o in self.orders.values():
            o.printOrder()
        print("Bids heap queue")
        print(self.bids)
        print("Ask heap queue")
        print(self.asks)
        print("Trades")
        for trade in self.trades:
            trade.printTrade()
        print("\n\n")