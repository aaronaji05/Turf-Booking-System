

"""
tree_ds.py - Phase 2: Hierarchical Structures
=============================================
Contains:
1. Standard Binary Tree (Level-order queue-based insertion for general structural storage).
2. Binary Search Tree (BST for O(log n) indexed booking ID lookups, deletions, and traversals).
"""


# ==============================================================================
# 1. STANDARD BINARY TREE (LEVEL-ORDER STRUCTURAL STORAGE)
# ==============================================================================

class BinaryTreeNode:
    """Represents a node in a general Binary Tree."""
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None


class BinaryTree:
    """Standard Binary Tree using level-order (queue-based) insertion."""
    def __init__(self):
        self.root = None

    def insert_level_order(self, data):
        new_node = BinaryTreeNode(data)
        if not self.root:
            self.root = new_node
            return True

        queue = [self.root]
        while queue:
            current = queue.pop(0)
            if not current.left:
                current.left = new_node
                return True
            else:
                queue.append(current.left)

            if not current.right:
                current.right = new_node
                return True
            else:
                queue.append(current.right)

    def level_order(self):
        """Returns nodes visited in breadth-first level order."""
        if not self.root:
            return []
        result = []
        queue = [self.root]
        while queue:
            curr = queue.pop(0)
            result.append(curr.data)
            if curr.left:
                queue.append(curr.left)
            if curr.right:
                queue.append(curr.right)
        return result

    def inorder(self):
        """In-order traversal (Left, Root, Right)."""
        result = []
        def traverse(node):
            if node:
                traverse(node.left)
                result.append(node.data)
                traverse(node.right)
        traverse(self.root)
        return result


# ==============================================================================
# 2. BINARY SEARCH TREE (BOOKING BST FOR LOGARITHMIC INDEXING)
# ==============================================================================

class TreeNode:
    """
    Represents one node in the Binary Search Tree.
    """

    def __init__(self, booking_id):
        self.booking_id = booking_id
        self.left = None
        self.right = None


class BookingBST:
    """
    Binary Search Tree for storing and searching Booking IDs.
    """

    def __init__(self):
        self.root = None

    # =====================================================
    # INSERT
    # =====================================================

    def insert(self, booking_id):
        new_node = TreeNode(booking_id)

        # If tree is empty
        if self.root is None:
            self.root = new_node
            return True

        current = self.root

        while True:

            # Smaller value → left
            if booking_id < current.booking_id:

                if current.left is None:
                    current.left = new_node
                    return True

                current = current.left

            # Larger value → right
            elif booking_id > current.booking_id:

                if current.right is None:
                    current.right = new_node
                    return True

                current = current.right

            # Duplicate ID
            else:
                return False

    # =====================================================
    # SEARCH
    # =====================================================

    def search(self, booking_id):
        current = self.root

        while current:

            if booking_id == current.booking_id:
                return True

            elif booking_id < current.booking_id:
                current = current.left

            else:
                current = current.right

        return False

    # =====================================================
    # DELETE
    # =====================================================

    def delete(self, booking_id):
        """
        Deletes a Booking ID from the Binary Search Tree.
        Returns True if deleted, False if ID was not found.
        """

        self.root, deleted = self._delete_node(self.root, booking_id)
        return deleted

    def _delete_node(self, node, booking_id):

        if node is None:
            return node, False

        # Search left
        if booking_id < node.booking_id:
            node.left, deleted = self._delete_node(node.left, booking_id)
            return node, deleted

        # Search right
        elif booking_id > node.booking_id:
            node.right, deleted = self._delete_node(node.right, booking_id)
            return node, deleted

        # Node found
        else:

            # Case 1: No children
            if node.left is None and node.right is None:
                return None, True

            # Case 2: Only right child
            if node.left is None:
                return node.right, True

            # Case 3: Only left child
            if node.right is None:
                return node.left, True

            # Case 4: Two children
            successor = self._find_min(node.right)
            node.booking_id = successor.booking_id
            node.right, _ = self._delete_node(
                node.right,
                successor.booking_id
            )

            return node, True

    def _find_min(self, node):
        current = node

        while current.left:
            current = current.left

        return current

    # =====================================================
    # INORDER TRAVERSAL
    # =====================================================

    def inorder(self):
        result = []

        def traverse(node):
            if node:
                traverse(node.left)
                result.append(node.booking_id)
                traverse(node.right)

        traverse(self.root)
        return result

    # =====================================================
    # PREORDER TRAVERSAL
    # =====================================================

    def preorder(self):
        result = []

        def traverse(node):
            if node:
                result.append(node.booking_id)
                traverse(node.left)
                traverse(node.right)

        traverse(self.root)
        return result

    # =====================================================
    # POSTORDER TRAVERSAL
    # =====================================================

    def postorder(self):
        result = []

        def traverse(node):
            if node:
                traverse(node.left)
                traverse(node.right)
                result.append(node.booking_id)

        traverse(self.root)
        return result
