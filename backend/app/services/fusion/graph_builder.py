import networkx as nx
from typing import List, Dict, Any
from backend.app.core.logger import logger
from backend.app.core.exceptions import VideoProcessingError

class KnowledgeGraphBuilder:
    """
    Service responsible for constructing a mathematical graph structure from extracted entities and relationships.
    Why it exists: To perform complex multi-hop reasoning (e.g., A -> B -> C), we need a topological data structure, not just a list of dictionaries.
    Responsibilities: Create nodes, add directed edges, attach metadata, and output a NetworkX DiGraph.
    How it connects: Follows Relationship Extraction. Prepares the data for storage (e.g., Neo4j).
    Future AI Modules: Enables Graph RAG algorithms like PageRank to find the most "central" concepts in a lecture.
    """

    def __init__(self):
        logger.info("Initializing Knowledge Graph Builder (NetworkX).")
        # DiGraph allows directed edges (A -> B is different from B -> A)
        self.graph = nx.DiGraph()

    def build_graph(self, fused_blocks: List[Dict[str, Any]], upload_id: str) -> nx.DiGraph:
        """
        Iterates over the fused blocks and constructs the graph nodes and edges.
        """
        logger.info(f"Building Knowledge Graph for video {upload_id}")
        
        try:
            for block in fused_blocks:
                linked_entities = block.get("linked_entities", [])
                relationships = block.get("relationships", [])
                
                # 1. Add Nodes
                for ent in linked_entities:
                    node_id = ent["id"]
                    # If the node already exists, NetworkX just updates its attributes
                    if not self.graph.has_node(node_id):
                        self.graph.add_node(
                            node_id, 
                            label=ent.get("label", "UNKNOWN"),
                            canonical_name=ent.get("canonical_name", node_id),
                            # Track which video this concept appeared in
                            source_videos={upload_id} 
                        )
                    else:
                        # Ensure this video ID is added to the node's source list
                        self.graph.nodes[node_id]["source_videos"].add(upload_id)

                # 2. Add Edges
                for rel in relationships:
                    source_id = rel["source_id"]
                    target_id = rel["target_id"]
                    predicate = rel["predicate"]
                    
                    # Prevent graphing edges if the nodes somehow don't exist
                    if self.graph.has_node(source_id) and self.graph.has_node(target_id):
                        if self.graph.has_edge(source_id, target_id):
                            # If edge exists, increment weight/evidence
                            self.graph[source_id][target_id]["weight"] += rel.get("confidence", 1.0)
                            # Add the specific timestamp block as evidence
                            self.graph[source_id][target_id]["evidence_timestamps"].append(block.get("start_time"))
                        else:
                            # Create new edge
                            self.graph.add_edge(
                                source_id, 
                                target_id, 
                                relationship=predicate,
                                weight=rel.get("confidence", 1.0),
                                evidence_timestamps=[block.get("start_time")]
                            )
                            
            node_count = self.graph.number_of_nodes()
            edge_count = self.graph.number_of_edges()
            logger.info(f"Graph construction complete. Nodes: {node_count}, Edges: {edge_count}")
            return self.graph
            
        except Exception as e:
            logger.error(f"Failed to build Knowledge Graph: {e}")
            raise VideoProcessingError(f"Graph construction failed: {e}")

    def serialize_graph(self) -> Dict[str, Any]:
        """
        Converts the NetworkX graph into a JSON-serializable node-link dictionary format.
        Useful for saving to disk or sending via REST API.
        """
        # Convert sets to lists for JSON serialization
        for _, data in self.graph.nodes(data=True):
            if "source_videos" in data and isinstance(data["source_videos"], set):
                data["source_videos"] = list(data["source_videos"])
                
        return nx.node_link_data(self.graph)
