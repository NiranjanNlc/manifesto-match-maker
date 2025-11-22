"""
Manifesto Matchmaker - Entry point
Modularized: each class lives in its own file under the agentic/ package.
"""

from agentic.agent.manifesto_agent import ManifestoAgent


if __name__ == "__main__":
    import os
    try:
        # optional: load .env if present
        from dotenv import load_dotenv  # type: ignore
        load_dotenv()
    except Exception:
        pass

    # Prefer Perplexity if available, else fallback to Google
    api_key = os.getenv('PPLX_API_KEY') or os.getenv('GOOGLE_API_KEY')
    provider = 'perplexity' if os.getenv('PPLX_API_KEY') else 'gemini'
    agent = ManifestoAgent(api_key=api_key, provider=provider)

    agent.update_user_context('priorities', {
        'economy': 5,
        'governance': 5,
        'education': 3,
        'health': 2,
        'localdev': 3,
    })

    agent.update_user_context('top_concern', 'corruption in government contracts')

    print("=== Query 1: Tool Use ===")
    response1 = agent.process_query("What does RSP say about governance and anti-corruption?")
    print(response1)

    print("\n=== Query 2: Multi-step Reasoning ===")
    response2 = agent.process_query(
        "Which party best matches my priorities? I care most about anti-corruption and job creation."
    )
    print(response2)

    print("\n=== Query 3: Memory & Context ===")
    response3 = agent.process_query(
        "How does my top match compare to Nepali Congress on the issues I mentioned earlier?"
    )
    print(response3)

    print("\n=== Conversation History ===")
    print(f"Exchanges: {len(agent.conversation_history)}")
    print(f"Context keys: {list(agent.user_context.keys())}")