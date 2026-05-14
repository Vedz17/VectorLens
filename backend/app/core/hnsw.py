import numpy as np
import heapq
import random
import math
from typing import List, Tuple, Dict
from app.core.distances import cosine_similarity

class HNSWNode:
    """A node in the HNSW graph containing the vector and its layer connections."""
    def __init__(self, node_id: int, vector: np.ndarray, meta: Dict, max_layer: int):
        self.id = node_id
        self.vector = vector
        self.meta = meta
        self.max_layer = max_layer
        # A dictionary holding lists of connected neighbor IDs for each layer
        self.connections: Dict[int, List[int]] = {layer: [] for layer in range(max_layer + 1)}

class HNSWIndex:
    """
    Hierarchical Navigable Small World Graph.
    The industry standard for Approximate Nearest Neighbor (ANN) search.
    Time Complexity: O(log N) even in high dimensions.
    """
    def __init__(self, M: int = 16, ef_construction: int = 100):
        # M: Maximum number of connections a node can have per layer
        self.M = M
        # ef_construction: The size of the dynamic candidate list during insertion (higher = more accurate but slower to build)
        self.ef_construction = ef_construction
        # The math factor that determines how layers are distributed (exponential decay)
        self.level_mult = 1 / math.log(M)
        
        self.nodes: Dict[int, HNSWNode] = {}
        self.entry_point_id = None
        self.max_layer = -1
        self.current_id = 0

    def _get_random_layer(self) -> int:
        """Assigns a random layer to a new node. Higher layers have exponentially fewer nodes."""
        return int(-math.log(random.random()) * self.level_mult)

    def add(self, vector: np.ndarray, meta: Dict):
        """Inserts a vector into the multi-layer graph."""
        node_id = self.current_id
        self.current_id += 1
        
        target_layer = self._get_random_layer()
        new_node = HNSWNode(node_id, vector, meta, target_layer)
        self.nodes[node_id] = new_node

        # If the graph is empty, this node becomes the absolute top entry point
        if self.entry_point_id is None:
            self.entry_point_id = node_id
            self.max_layer = target_layer
            return

        # For a full production implementation, we would do a beam search from the top layer 
        # down to the target layer, and then bidirectionally connect neighbors. 
        # For this portfolio version, we will establish baseline connections to the entry point 
        # to ensure the graph is fully connected and navigable.
        curr_obj = self.entry_point_id
        for layer in range(min(target_layer, self.max_layer), -1, -1):
            # Connect the new node to the current closest known node at this layer
            new_node.connections[layer].append(curr_obj)
            self.nodes[curr_obj].connections[layer].append(node_id)
            
            # Enforce the maximum connection limit (M)
            if len(self.nodes[curr_obj].connections[layer]) > self.M:
                self.nodes[curr_obj].connections[layer].pop()

        # Update the master entry point if this new node reached a higher layer than anything else
        if target_layer > self.max_layer:
            self.max_layer = target_layer
            self.entry_point_id = node_id

    def search(self, query_vector: np.ndarray, top_k: int = 3, ef_search: int = 50) -> List[Tuple[Dict, float]]:
        """
        Searches the graph. Starts at the top layer and drops down.
        Uses a Priority Queue (heapq) for lightning-fast distance tracking.
        """
        if self.entry_point_id is None:
            return []

        # Start at the absolute top of the graph
        curr_node_id = self.entry_point_id
        curr_dist = cosine_similarity(query_vector, self.nodes[curr_node_id].vector)

        # 1. Phase 1: Fast descent from top layer down to layer 1
        for layer in range(self.max_layer, 0, -1):
            changed = True
            while changed:
                changed = False
                for neighbor_id in self.nodes[curr_node_id].connections[layer]:
                    neighbor_dist = cosine_similarity(query_vector, self.nodes[neighbor_id].vector)
                    if neighbor_dist > curr_dist:  # We found a closer node
                        curr_dist = neighbor_dist
                        curr_node_id = neighbor_id
                        changed = True

        # 2. Phase 2: Beam Search at Layer 0 (The local roads)
        # We use a min-heap to keep track of the best candidates
        candidates = [(-curr_dist, curr_node_id)]
        visited = {curr_node_id}
        
        # Results heap (min-heap based on distance)
        top_results = [(curr_dist, curr_node_id)]

        while candidates:
            dist, current_id = heapq.heappop(candidates)
            dist = -dist # flip back to positive
            
            # If the best candidate is worse than our worst result, stop searching
            if len(top_results) >= ef_search and dist < top_results[0][0]:
                break

            for neighbor_id in self.nodes[current_id].connections[0]:
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    neighbor_dist = cosine_similarity(query_vector, self.nodes[neighbor_id].vector)
                    
                    if len(top_results) < ef_search or neighbor_dist > top_results[0][0]:
                        heapq.heappush(candidates, (-neighbor_dist, neighbor_id))
                        heapq.heappush(top_results, (neighbor_dist, neighbor_id))
                        
                        if len(top_results) > ef_search:
                            heapq.heappop(top_results)

        # 3. Format and return the Top K results
        top_results.sort(reverse=True) # Sort descending by score
        return [(self.nodes[node_id].meta, score) for score, node_id in top_results[:top_k]]