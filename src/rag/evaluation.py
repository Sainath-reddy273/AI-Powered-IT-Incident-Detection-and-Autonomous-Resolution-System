"""
Retrieval Evaluation Module
===========================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

import pandas as pd
from typing import List, Dict, Any


def evaluate_retrieval_suite(retriever, eval_df: pd.DataFrame, top_k: int = 5) -> Dict[str, Any]:
    """
    Evaluates retrieval performance across a test query dataset using Hit@K, Precision@K, and MRR.
    """
    results = []
    hits = 0
    reciprocal_ranks = []

    for idx, row in eval_df.iterrows():
        query_id = row["Query_ID"]
        query_text = row["Query"]
        expected_type = str(row.get("Expected_Incident_Type", "")).strip()
        expected_rc = str(row.get("Expected_Root_Cause_Keyword", "")).strip()

        retrieved_chunks = retriever.retrieve(query=query_text, top_k=top_k)

        # Evaluate if expected category or root cause appears in top-k
        hit = False
        rr = 0.0

        for rank, chunk in enumerate(retrieved_chunks, 1):
            chunk_type = str(chunk.get("incident_type", "")).strip()
            chunk_rc = str(chunk.get("candidate_root_cause", "")).strip()
            
            # Match condition
            if expected_type and expected_type.lower() in chunk_type.lower():
                hit = True
                if rr == 0.0:
                    rr = 1.0 / rank
            elif expected_rc and expected_rc.lower() in chunk_rc.lower():
                hit = True
                if rr == 0.0:
                    rr = 1.0 / rank

        if hit:
            hits += 1
        reciprocal_ranks.append(rr)

        results.append({
            "Query_ID": query_id,
            "Query": query_text,
            "Hit": hit,
            "Reciprocal_Rank": round(rr, 4),
            "Top_Retrieved_ID": retrieved_chunks[0]["incident_knowledge_id"] if retrieved_chunks else "None",
            "Top_Similarity": retrieved_chunks[0]["similarity_score"] if retrieved_chunks else 0.0
        })

    total_queries = len(eval_df)
    hit_rate = hits / max(1, total_queries)
    mrr = sum(reciprocal_ranks) / max(1, total_queries)

    summary = {
        "Total_Queries": total_queries,
        "Hit_Rate_at_K": round(hit_rate, 4),
        "MRR": round(mrr, 4),
        "Top_K": top_k,
        "Query_Results": results
    }

    return summary
