class DirectedCycle:
    
    """
    Find a directed cycle in a digraph using depth-first search.

    Runs DFS from every unvisited vertex and keeps track of the vertices
    on the current path (on_stack). An edge v -> w where w is still on
    the path is a back edge, which closes a directed cycle. The search
    stops at the first cycle found.

    Both a recursive and an iterative DFS are available. The iterative
    version avoids Python's recursion limit on deep graphs.

    Args:
        digraph: Adjacency lists as {vertex: [adjacent vertices]}.
            Every adjacent vertex must also be a key.
        recursive: If True, use the recursive DFS. Default False.

    Raises:
        ValueError: If an adjacent vertex is not a key of the digraph.

    Example:
        >>> dc = DirectedCycle({0: [1], 1: [2], 2: [0]})
        >>> dc.has_cycle()
        True
        >>> dc.cycle()
        [0, 1, 2, 0]

    Complexity:
        O(V + E) time for the recursive version; the iterative one is
        O(V^2 + E) in the worst case (see _dfs_nonrecursive).
        O(V) memory.
    """

    def __init__(self, digraph:dict, recursive:bool=False):
    
        self.digraph = digraph
        self.recursive = recursive
    
        #validation 
        self._validation = Validate()
        self._validation._illegal_neighboors(digraph)

        self.dict_visited, self.dict_edgeto, self.dict_on_stack = self.empty_dfs(self.digraph)
       
        # Stores the first cycle found
        self._cycle = []

        self._directedcycle()
        

    def __str__(self):
        return f"Directed Cycle Algorithm"

    def __repr__(self):
        return f"Directed Cycle Algorithm - Input: digraph[dict]; recursive[bool]"

    @staticmethod
    def empty_dfs(graph):
        """
            Build the initial search state for every vertex of the digraph.
    
            Args:
                digraph: Adjacency lists as {vertex: [adjacent vertices]}.
    
            Returns:
                A tuple (visited, edge_to):
                    visited: {vertex: False} for every vertex.
                    edge_to: {vertex: None} for every vertex.
                    on_stack: {vertex: False} for every vertex.
    
            Complexity:
                O(V) time; O(V) memory. Only the keys are traversed,
                never the adjacency lists.
        """
    
        visit = {i: False for i in graph.keys()}
        edgeto = {i: None for i in graph.keys()}
        onStack = {i: False for i in graph.keys()}
        return visit, edgeto, onStack
    
    def _dfs(self, father, vertice:int):
    
        """
        Recursive DFS from `vertice` that stops at the first directed cycle.

        Marks `vertice`, records `father` as its parent, and keeps it on the
        current path (on_stack) until all its neighbors are done. An edge
        vertice -> w where w is still on the path is a back edge: a cycle.

        Args:
            father: Vertex from which `vertice` was reached,
                or None if `vertice` is the source.
            vertice: Vertex being visited.

        Complexity:
            Over the whole search: O(V + E) time. O(V) memory for the
            recursion stack in the worst case (a long chain).
        """

        self._validation._illegal_range_input(self.digraph, vertice)
        
        self._mark(father, vertice)
        self.dict_on_stack[vertice] = True
        
        for w in self.digraph[vertice]:

            if self._cycle:
                break

            if not self.dict_visited[w]:

                self._dfs(vertice, w)

            elif self.dict_on_stack[w]:

                self._build_cycle(vertice, w)
                break

        self.dict_on_stack[vertice] = False
    
    def _dfs_nonrecursive(self, father, vertice:int):

        """
        Iterative DFS from `vertice` that stops at the first directed cycle.

        Uses an explicit stack and one iterator per vertex. A vertex enters
        the current path (on_stack) when pushed and leaves it when popped,
        i.e. when its iterator is exhausted. An edge v -> w where w is still
        on the path is a back edge: a cycle.

        Args:
            father: Vertex from which `vertice` was reached, or None.
            vertice: Source vertex of this search.

        Complexity:
            O(V) per call to build the iterator dict, plus O(V + E) for the
            traversal overall. Called once per DFS root, so O(V^2 + E) in the
            worst case (many components). O(V) memory. No recursion limit.
        """
    
        self._validation._illegal_range_input(self.digraph, vertice)
    
        adj = {v: iter(self.digraph[v]) for v in self.digraph}
        stack = []
    
        self._mark(father, vertice)
        self.dict_on_stack[vertice] = True
        stack.append(vertice)
    
        while stack and not self._cycle:

            v = stack[-1]

            try:
                w = next(adj[v])

                if not self.dict_visited[w]:

                    self._mark(v, w)
                    self.dict_on_stack[w] = True
                    stack.append(w)

                elif self.dict_on_stack[w]:

                    self._build_cycle(v, w)

            except StopIteration:

                finished = stack.pop()
                self.dict_on_stack[finished] = False

        # Clear the active DFS path if a cycle was found
        for v in stack:
            self.dict_on_stack[v] = False
    
    def _mark(self, father, index:int):
        """
            Mark `vertice` as visited and store its parent in the DFS tree.
    
            Args:
                father: Parent of `vertice`, or None for the source.
                vertice: Vertex being marked.
    
            Complexity:
                O(1) time and memory.
        """
    
        self.dict_visited[index] = True
        self.dict_edgeto[index] = father

    def _build_cycle(self, vertice: int, ancestor: int):
        """
        Reconstruct the cycle closed by the back edge vertice -> ancestor.

        Walks edge_to from `vertice` back to `ancestor`, reverses the path,
        and closes it with `ancestor`. Stores the result in self._cycle.

        Example:
            edges 1 -> 2 -> 3 -> 1, back edge 3 -> 1  =>  [1, 2, 3, 1]

        Args:
            vertice: Tail of the back edge (current vertex).
            ancestor: Head of the back edge (vertex already on the path).

        Complexity:
            O(L) time and memory, where L is the cycle length.
        """

        path = [vertice]
        current = vertice

        while current != ancestor:

            current = self.dict_edgeto[current]
            path.append(current)

        path.reverse()
        path.append(ancestor)

        self._cycle = path

    def _directedcycle(self):
        """
        Run DFS from every unvisited vertex.

        Stops as soon as the first directed cycle is found.

        Complexity:
            O(V + E) time.
            O(V) memory.
        """

        for v in self.digraph:

            if self._cycle:
                break

            if not self.dict_visited[v]:

                if self.recursive:
                    self._dfs(None, v)
                else:
                    self._dfs_nonrecursive(None, v)

    def has_cycle(self) -> bool:
        """
        Returns True if a directed cycle exists.
        """

        return bool(self._cycle)

    def cycle(self):
        """
        Returns the first directed cycle found.

        Returns None if no cycle exists.
        """

        return self._cycle.copy() if self._cycle else None


class Validate:
    """Input validation helpers for Directed DFS"""
    
    def __init__(self):
        pass

    def __str__(self):
        return f"Depth-First Search algorithm Validation"

    def __repr__(self):
        return f"Validation DFS algorithm - input: digraph [dict], start vertice [int]"
            
    @staticmethod
    def _illegal_range_input(digraph, start):
        if not (start in digraph.keys()):
            raise ValueError(f"The input must be between 0 and {len(digraph.keys())-1}")

    @staticmethod
    def _illegal_neighboors(digraph):
        
        mainkeys = list(digraph.keys())

        for i in digraph.values():
            if not set(i).issubset(set(mainkeys)):
                raise ValueError(f"The values in the dictionary must be between 0 and {len(digraph.keys())-1}")


if __name__ == "__main__":

    # no cycle
    dc = DirectedCycle({0: [1], 1: [2], 2: []})
    print(dc.has_cycle(), dc.cycle())   # False None

    # simple cycle
    dc = DirectedCycle({0: [1], 1: [2], 2: [0]})
    print(dc.has_cycle(), dc.cycle())   # True [0, 1, 2, 0]

    # self-loop
    dc = DirectedCycle({0: [0]})
    print(dc.has_cycle(), dc.cycle())   # True [0, 0]

    # cross edge, not a cycle
    dc = DirectedCycle({0: [1, 2], 1: [], 2: [1]})
    print(dc.has_cycle(), dc.cycle())   # False None

    # recursive mode
    dc = DirectedCycle({0: [1], 1: [2], 2: [0]}, recursive=True)
    print(dc.has_cycle(), dc.cycle())   # True [0, 1, 2, 0]