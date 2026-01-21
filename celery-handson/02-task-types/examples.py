"""
Celery Task Pattern Examples

Run worker first:
    celery -A tasks worker --loglevel=info

Then run this:
    python examples.py
"""

from celery import chain, group, chord
from tasks import (
    add, multiply, subtract, sum_list, average_list,
    fetch_url, process_data, save_result
)


def example_chain():
    """Chain: Sequential task execution"""
    print("\n" + "=" * 50)
    print("CHAIN: Sequential Tasks")
    print("=" * 50)
    
    # (2 + 2) -> (* 10) -> (- 5)
    # 4 -> 40 -> 35
    workflow = chain(
        add.s(2, 2),       # Returns 4
        multiply.s(10),    # Receives 4, returns 40
        subtract.s(5)      # Receives 40, returns 35
    )
    
    result = workflow.apply_async()
    print(f"Task ID: {result.id}")
    print(f"Result: {result.get(timeout=30)}")  # Should be 35


def example_group():
    """Group: Parallel task execution"""
    print("\n" + "=" * 50)
    print("GROUP: Parallel Tasks")
    print("=" * 50)
    
    # Run multiple additions in parallel
    workflow = group(
        add.s(1, 1),   # 2
        add.s(2, 2),   # 4
        add.s(3, 3),   # 6
        add.s(4, 4),   # 8
    )
    
    result = workflow.apply_async()
    print(f"Task ID: {result.id}")
    print(f"Results: {result.get(timeout=30)}")  # [2, 4, 6, 8]


def example_chord():
    """Chord: Parallel tasks + callback"""
    print("\n" + "=" * 50)
    print("CHORD: Parallel + Callback")
    print("=" * 50)
    
    # Run additions in parallel, then sum all results
    workflow = chord(
        [add.s(i, i) for i in range(5)],  # [0, 2, 4, 6, 8]
        sum_list.s()                        # Sum = 20
    )
    
    result = workflow.apply_async()
    print(f"Task ID: {result.id}")
    print(f"Sum of parallel results: {result.get(timeout=30)}")


def example_real_world_chain():
    """Real-world example: Fetch -> Process -> Save"""
    print("\n" + "=" * 50)
    print("REAL-WORLD CHAIN: Fetch -> Process -> Save")
    print("=" * 50)
    
    workflow = chain(
        fetch_url.s("https://example.com/data"),
        process_data.s(),
        save_result.s()
    )
    
    result = workflow.apply_async()
    print(f"Task ID: {result.id}")
    print(f"Final result: {result.get(timeout=30)}")


def example_parallel_fetch():
    """Parallel URL fetching with aggregation"""
    print("\n" + "=" * 50)
    print("PARALLEL FETCH: Multiple URLs")
    print("=" * 50)
    
    urls = [
        "https://api.example.com/users",
        "https://api.example.com/products",
        "https://api.example.com/orders",
    ]
    
    # Fetch all URLs in parallel, then process results
    workflow = group(
        chain(fetch_url.s(url), process_data.s())
        for url in urls
    )
    
    result = workflow.apply_async()
    print(f"Task ID: {result.id}")
    results = result.get(timeout=30)
    
    for r in results:
        print(f"  - {r['url']}: {r['word_count']} words")


def example_immutable_signature():
    """Immutable signatures (.si()) ignore previous results"""
    print("\n" + "=" * 50)
    print("IMMUTABLE SIGNATURES")
    print("=" * 50)
    
    # .s() - receives result from previous task
    # .si() - ignores previous result, uses only provided args
    
    workflow = chain(
        add.s(10, 10),      # Returns 20
        add.si(5, 5),       # Ignores 20, returns 10
        multiply.s(2)       # Receives 10, returns 20
    )
    
    result = workflow.apply_async()
    print(f"Result: {result.get(timeout=30)}")  # 20


def main():
    print("=" * 50)
    print("Celery Task Pattern Examples")
    print("Make sure worker is running:")
    print("  celery -A tasks worker --loglevel=info")
    print("=" * 50)
    
    example_chain()
    example_group()
    example_chord()
    example_real_world_chain()
    example_parallel_fetch()
    example_immutable_signature()
    
    print("\n" + "=" * 50)
    print("All examples completed!")
    print("=" * 50)


if __name__ == "__main__":
    main()
