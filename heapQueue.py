from queue import Queue

class Node:
    def __init__(self, key, val, parent = None, leftChild = None, rightChild = None):
        self.key = key
        self.val = val
        self.parent = parent
        self.left = leftChild
        self.right = rightChild
    
    def minChild(self):
        minChild: Node = self.left
        if not minChild:
            return self.right
        if self.right and self.right.key < minChild.key:
            minChild = self.right
        return minChild
    
    def printNode(self, newLine = True):
        if newLine:
            print("(",self.key,",",self.val,")")
        else:
            print("(",self.key,",",self.val,")",end="")

class CustomHeap:
    def __init__(self):
        self.root: Node = None
        self.last: Node = None
        self.size = 0

    def __len__(self):
        return self.size
    
    def __bool__(self):
        return self.size > 0
    
    def peek(self):
        """Return min key/value without removing"""
        if self.isEmpty():
            return None
        return self.root.key, self.root.val

    def isEmpty(self):
        return self.size == 0

    def swapUp(self, child: Node):
        parent: Node = child.parent
        if not parent:  # child is root
            return
        # grandchildren
        childLeft: Node = child.left
        childRight: Node = child.right
        grandparent: Node = parent.parent
        parent.parent = child
        if child == parent.left:
            child.left = parent
            child.right = parent.right
            if parent.right:
                parent.right.parent = child
        else:
            child.left = parent.left
            child.right = parent
            if parent.left:
                parent.left.parent = child
        parent.left = childLeft
        parent.right = childRight
        if childLeft:
            childLeft.parent = parent
        if childRight:
            childRight.parent = parent
        # grandparent
        child.parent = grandparent
        if grandparent: # i.e. parent is not root
            if parent == grandparent.left:
                grandparent.left = child
            else:
                grandparent.right = child
        else:   # i.e. parent is root
            self.root = child

    def swapNodes(self, node1: Node, node2: Node):
        if node1 == node2:
            return
        if node1.parent == node2:
            self.swapUp(node1)
        elif node2.parent == node1:
            self.swapUp(node2)
        else:
            p1: Node = node1.parent
            p2: Node = node2.parent
            left1: Node = node1.left
            right1: Node = node1.right
            left2: Node = node2.left
            right2: Node = node2.right
            # change parents
            node1.parent = p2
            node2.parent = p1
            if p1 == p2:    # siblings case
                if p1.left == node1:
                    p1.left = node2
                    p1.right = node1
                else:
                    p1.left = node1
                    p1.right = node2
            else:
                if p1:
                    if p1.left == node1:
                        p1.left = node2
                    else:
                        p1.right = node2
                else:   # node1 was the root
                    self.root = node2
                if p2:
                    if p2.left == node2:
                        p2.left = node1
                    else:
                        p2.right = node1
                else:   # node2 was the root
                    self.root = node1
            # change children
            node1.left = left2
            node1.right = right2
            node2.left = left1
            node2.right = right1
            if left1:
                left1.parent = node2
            if right1:
                right1.parent = node2
            if left2:
                left2.parent = node1
            if right2:
                right2.parent = node1
        # update last node
        if node1 == self.last:
            self.last = node2
        elif node2 == self.last:
            self.last = node1
    
    def upheap(self, node: Node):
        while node != self.root and node.key < node.parent.key:
            self.swapNodes(node,node.parent)
    
    def downheap(self, node: Node):
        minChild = node.minChild()
        while minChild and node.key > minChild.key:
            self.swapNodes(minChild,node)
            minChild = node.minChild()
    
    def newLast(self, key, value):
        """
        Find insertion point for next node in complete binary tree, starting from the current last node.
        Algorithm:
        1. Walk up until we're at root or a left child
        2. If not root, go to parent's right sibling
        3. Walk all the way down-left
        This gives the next available position in BFS order.
        """
        newNode: Node = Node(key=key,val=value)
        current: Node = self.last
        self.last = newNode
        if not current:
            self.root = newNode
            return newNode
        while current != self.root and current == current.parent.right:
            current = current.parent
        # now current is root or left child
        if current != self.root:
            parent: Node = current.parent
            current = parent.right
            # Null right child case:
            if not current:
                parent.right = newNode
                newNode.parent = parent
                return newNode
        # now current is root or first right child
        while current.left:
            current = current.left
        current.left = newNode
        newNode.parent = current
        return newNode
    
    def prevLast(self):
        """ Symmetric to newLast """
        current: Node = self.last
        if not current or current == self.root:
            return None
        while current != self.root and current == current.parent.left:
            current = current.parent
        # Now current is right child or root
        if current != self.root:
            current = current.parent.left
        while current.right:
            current = current.right
        return current
    
    # cut a node's subheap from the main heap
    # if node is the root, cut the whole heap
    def cut(self, node: Node):
        parent: Node = node.parent
        if parent:
            if node == parent.left:
                parent.left = None
            else:
                parent.right = None
        else:
            self.root = None
    
    def remove(self, node: Node):
        last = self.last
        self.swapNodes(node,last)
        # remove node
        self.last = self.prevLast()
        self.cut(node)
        self.size -= 1
        if self.isEmpty():
            return
        # update heap
        if last.parent and last.key < last.parent.key:
            self.upheap(last)
        else:
            self.downheap(last)
            
    def insert(self, key, value):
        node = self.newLast(key=key,value=value)
        self.upheap(node)
        self.size += 1
        return node
    
    def pop(self):
        if self.isEmpty():
            return None
        root = self.root
        key, val = root.key, root.val
        self.remove(root)        
        return key, val

    def printPQ(self):
        if self.isEmpty():
            print("PQ is empty!")
        else:
            print("PQ is the following")
            q = Queue()
            q.put(self.root)
            while not q.empty():
                cur: Node = q.get()
                cur.printNode(False)
                if cur != self.root:
                    print(" parent: ", end="")
                    cur.parent.printNode(False)
                else:
                    print(" (root)", end="")
                left: Node = cur.left
                if left:
                    q.put(left)
                    print(" left: ", end="")
                    left.printNode(False)
                right: Node = cur.right
                if right:
                    q.put(right)
                    print(" right: ", end="")
                    right.printNode(False)
                print()
            print("last: ", end = "")
            self.last.printNode()
    
    def __str__(self):
        if self.isEmpty():
            return "PQ is empty!"
        else:
            res = "[ "
            q = Queue()
            q.put(self.root)
            while not q.empty():
                cur: Node = q.get()
                res = res + "(" + str(cur.key) + ", " + str(cur.val) + ")"
                left: Node = cur.left
                if left:
                    q.put(left)
                right: Node = cur.right
                if right:
                    q.put(right)
            return res + " ]"