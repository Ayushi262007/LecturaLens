from typing import Dict, Any
import networkx as nx
from backend.app.core.logger import logger

class KnowledgeGraphEvaluator:
    """
    Module 7: Evaluates the structural quality of the Knowledge Graph from Phase 5.
    Why it exists: A disconnected or sparse graph cannot support multi-hop reasoning.
    Responsibilities: Compute graph density, average degree, node/edge count, and connected component count.
    How it connects: Loads the serialized NetworkX graph from Phase 5 storage.
    """

    @staticmethod
    def evaluate(graph_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Accepts the node-link JSON format from Phase 5's graph_builder.serialize_graph().
        """
        logger.info("Running Knowledge Graph Evaluation")
        try:
            G = nx.node_link_graph(graph_data)
            n_nodes = G.number_of_nodes()
            n_edges = G.number_of_edges()
            density = round(nx.density(G), 6)
            avg_degree = round(sum(d for _, d in G.degree()) / n_nodes, 4) if n_nodes > 0 else 0.0
            components = nx.number_weakly_connected_components(G) if G.is_directed() else nx.number_connected_components(G)

            metrics = {
                "nodes": n_nodes, "edges": n_edges,
                "density": density, "avg_degree": avg_degree,
                "connected_components": components,
            }
            logger.info(f"Graph Metrics: {metrics}")
            return metrics
        except Exception as e:
            logger.error(f"Graph evaluation failed: {e}")
            return {"error": str(e)}
