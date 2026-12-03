
class DepthFirstOrder:
    """
    Post-order of a depth-first search over the whole digraph.

    Runs a DFS from every vertex not yet visited, in key order, and
    records each vertex at the moment it finishes (all its neighbors
    have been explored). The reversed post-order is the input that
    Kosaraju-Sharir needs to find strongly connected components.

    Args:
        digraph: Adjacency lists as {vertex: [adjacent vertices]}.
            Every neighbor must also appear as a key.
        recursive: If True, use the recursive DFS (limited by Python's
            recursion depth, ~1000). Default False (iterative).

    Raises:
        ValueError: If a neighbor is not a key of `digraph`.

    Complexity:
        Construction: O(V + E) time; O(V) extra memory.
        post() / reverse(): O(1) / O(V).

    Example:
        >>> g = {0: [1, 2], 1: [3], 2: [], 3: [], 4: [2]}
        >>> DepthFirstOrder(g).post()
        [3, 1, 2, 0, 4]
        >>> DepthFirstOrder(g).reverse()
        [4, 0, 2, 1, 3]
    """

    def __init__(self, digraph:dict, recursive:bool=False):

        self.digraph = digraph
        self.recursive = recursive

        #validation 
        self._validation = Validate()
        self._validation._illegal_neighboors(digraph)

        self.dict_visited, self.dict_edgeto = self.empty_dfs(self.digraph)
        self.PostOrder = []

        #run
        self._dephtfirstorder()


    def __str__(self):
        return f"Depth First Order Algorithm"

    
    def __repr__(self):
        return f"Depth First Order Algorithm - Input: Digraph (G) [dictionary]"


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
    
            Complexity:
                O(V) time; O(V) memory. Only the keys are traversed,
                never the adjacency lists.
        """
    
        visit = {i: False for i in graph.keys()}
        edgeto = {i: None for i in graph.keys()}
        return visit, edgeto

    def _dfs(self, father, vertice:int):
    
        """
            Recursively visit every vertex reachable from `vertice`.
    
            Marks `vertice`, records `father` as its parent in the DFS tree,
            then recurses into each adjacent vertex not yet visited.
    
            Args:
                father: Vertex from which `vertice` was reached,
                    or None if `vertice` is the source.
                vertice: Vertex being visited.
    
            Complexity:
                Over the whole search: O(V + E) time, since each vertex is
                marked once and each edge is examined once. O(V) memory for
                the recursion stack in the worst case (a long chain).
        """

        self._validation._illegal_range_input(self.digraph, vertice)
        
        self._mark(father, vertice)
        
        for i in self.digraph[vertice]:
            if not self.dict_visited[i]:
                self._dfs(vertice, i)
        self.PostOrder.append(vertice)

    def _dfs_nonrecursive(self, father, vertice:int):

        """
        Iterative DFS from `vertice`, recording post-order.

        Uses an explicit stack and one iterator per vertex. A vertex is
        marked when pushed and appended to the post-order when popped
        (its iterator is exhausted, so all neighbors are done).

        Args:
            father: Vertex from which `vertice` was reached, or None.
            vertice: Source vertex of this search.

        Complexity:
            Over the whole search: O(V + E) time; O(V) memory for the
            stack and iterators. No recursion limit.
        """
    
        self._validation._illegal_range_input(self.digraph, vertice)
    
        adj = {v: iter(self.digraph[v]) for v in self.digraph}
        stack = []
    
        self._mark(father, vertice)
        stack.append(vertice)
    
        while stack:
    
            v = stack[-1]
    
            try:
                w = next(adj[v])
    
                if not self.dict_visited[w]:
    
                    self._mark(v, w)
    
                    stack.append(w)
    
            except StopIteration:
    
                finished = stack.pop()
                self.PostOrder.append(finished)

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

    def _dephtfirstorder(self):

        """
        Start a DFS from every vertex not visited yet.

        `visited` is shared by all searches, so each vertex is explored
        only once and the total cost stays O(V + E).

        Complexity:
            O(V + E) time.
        """

        for i in self.digraph.keys():
            if not self.dict_visited[i]:

                if self.recursive:
                    self._dfs(None, i)
                else:
                    self._dfs_nonrecursive(None, i)

    def post(self):

        """
        Return the vertices in post-order (the order they finished).

        Returns:
            List of vertices.

        Complexity:
            O(1) (returns the internal list; do not modify it).
        """

        return self.PostOrder

    def reverse(self):

        """
        Return the post-order reversed.

        Used by Kosaraju-Sharir. Not to be confused with
        Digraph.reverse(), which flips the edges of a graph.

        Returns:
            New list of vertices.

        Complexity:
            O(V) time and memory.
        """
        
        return self.PostOrder[::-1]

class Validate:
    """Input validation helpers for Depth First Order"""
    
    def __init__(self):
        pass

    def __str__(self):
        return f"Depth First Order Algorithm Validation"

    def __repr__(self):
        return f"Validation of Depth First Order algorithm - input: digraph [dict]"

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

    digraph = {0: [1, 2], 1: [3], 2: [], 3: [], 4: [2]}

    #test 1 - iterative
    dfo = DepthFirstOrder(digraph)
    print("post:   ", dfo.post(),    "  expected: [3, 1, 2, 0, 4]")
    print("reverse:", dfo.reverse(), "  expected: [4, 0, 2, 1, 3]")

    #test 2 - recursive (must give the same result)
    dfo = DepthFirstOrder(digraph, recursive=True)
    print("post:   ", dfo.post(),    "  expected: [3, 1, 2, 0, 4]")
    print("reverse:", dfo.reverse(), "  expected: [4, 0, 2, 1, 3]")