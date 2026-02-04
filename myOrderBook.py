import heapq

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
        if order:
            self.qty: int = order.qty    # store the remaining qty of the order
        else:
            self.qty = 0

class OrderList:
    def __init__(self, price: float):
        self.price = price
        # self.totalQty = 0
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
        # self.totalQty += node.qty
        # self.totalQty += node.order.qty
        return node
    def first(self):
        if self.isEmpty():
            return None
        return self.head.next
    def remove(self, node: OrderNode):
        node.prev.next = node.next
        node.next.prev = node.prev
        # self.totalQty -= node.qty
        # self.totalQty -= node.order.qty
    def isEmpty(self) -> bool:
        return self.head.next == self.tail
    def printList(self):
        print("Order List for price",self.price)
        first: OrderNode = self.head.next
        while first != self.tail:
            print(str(first.order.id)+"("+str(first.qty)+") ", end="")
            first = first.next
        print()


class OrderBook:

    def __init__(self, name: str):
        self.name = name
        self.bids = []                  # max heapq for bids
        self.asks = []                  # min heapq for asks
        self.orders = {}                # map each order_id with the Order object
        self.ordersHistory = {}         # save all the orders
        self.trades: list[Trade] = []   # trade history
        self.bid_list_dict = {}         # bid price -> order list dict
        self.ask_list_dict = {}         # ask price -> order list dict
        self.order_id_node_dict = {}    # order -> node dict
        self.orderCount: int = 0        # order counter

    def placeOrder(self, isBuy: bool, isMarket: bool, qty: float, price: float = None):
        self.orderCount += 1        # increase order count
        order_id = self.orderCount  # id = order count
        order = Order(order_id,isBuy,isMarket,qty,price)    # create the new order
        self.ordersHistory[order_id] = Order(order_id,isBuy,isMarket,qty,price)
        if order.isMarket:
            self.executeMarketOrder(order)
        else:
            self.orders[order_id] = order   # add order_id to the dict only for limit orders
            self.placeLimitOrder(order)

    def placeLimitOrder(self, order: Order):
        self.checkTrades(order) # execute the possible trades
        if order.qty > 0:       # add the order to the corresponding heap if the remaining qty is positive
            if order.isBuy:
                priceList = self.bid_list_dict.get(order.price)
                if priceList is None:   # add the price to the heap if not already in
                    priceList = OrderList(order.price)
                    heapq.heappush(self.bids, (-order.price, priceList))
                    self.bid_list_dict[order.price] = priceList
            else:
                priceList = self.ask_list_dict.get(order.price)
                if priceList is None:   # add the price to the heap if not already in
                    priceList = OrderList(order.price)
                    heapq.heappush(self.asks,(order.price,priceList))
                    self.ask_list_dict[order.price] = priceList
            # create a node for the order, store it in the order -> node dice and update the node's remaining qty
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

    def executeTrade(self, tradeOrder: Order, best_price: float):
        # BUY / SELL
        isBuy = tradeOrder.isBuy
        price_dict = self.ask_list_dict if isBuy else self.bid_list_dict
        orderList: OrderList = price_dict[best_price]
        heap = self.asks if isBuy else self.bids
        # define best_price_node and best_price_order
        best_price_node = orderList.first()
        best_price_order = best_price_node.order
        # update quantities
        trade_qty = min(tradeOrder.qty,best_price_order.qty)
        tradeOrder.qty -= trade_qty
        best_price_order.qty -= trade_qty
        if best_price_order.qty == 0:   # remove best_price_order if fully filled 
            orderList.remove(best_price_node)
            del self.orders[best_price_order.id]
            del self.order_id_node_dict[best_price_order.id]
            # remove list from heap if it gets empty
            if orderList.isEmpty():
                heapq.heappop(heap)
                del price_dict[best_price]
        if tradeOrder.qty == 0 and not tradeOrder.isMarket: # remove (limit) tradeOrder if fully filled
            del self.orders[tradeOrder.id]
        # record trade
        sell_order = best_price_order if isBuy else tradeOrder
        buy_order = tradeOrder if isBuy else best_price_order
        self.trades.append(Trade(sell_order,buy_order,best_price,trade_qty))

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
            orderList: OrderList = self.bid_list_dict[order.price]  # get the order's list in heap
        else:
            orderList: OrderList = self.ask_list_dict[order.price]
        del self.order_id_node_dict[order_id]   # remove from order_id -> node dict
        del self.orders[order_id]               # remove from orders dict
        orderList.remove(orderNode)             # remove order's node from order list
        # best practise: remove the order list from the heap directly if the list gets empty (requires implementing custom heap)
        # for now, the list will be removed when the price becomes best price
        return True

    # Lazy deletion
    def get_best_bid(self):
        while self.bids and self.bids[0][1].isEmpty():
            price = -self.bids[0][0]
            del self.bid_list_dict[price] # remove order list from price -> orderlist dict
            heapq.heappop(self.bids)                # Clean up empty levels
        if not self.bids:
            return None
        return -self.bids[0][0]
    
    def get_best_ask(self):
        while self.asks and self.asks[0][1].isEmpty():
            heapq.heappop(self.asks)  # Clean up empty levels
            del self.ask_list_dict[self.asks[0][0]]
        if not self.asks:
            return None
        return self.asks[0][0]
    
    def print_book(self):
        print("Order book for",self.name)
        print("Orders")
        for o in self.orders.values():
            o.printOrder()
        print("Bids heap queue")
        for list in self.bids:
            list[1].printList()
        # print(self.bids)
        print("Ask heap queue")
        for list in self.asks:
            list[1].printList()
        print("Trades")
        for trade in self.trades:
            trade.printTrade()
        print("\n\n")