from backend.chunking.tokenizer import TokenCounter


def test_token_counter():

    counter = TokenCounter()

    text = "RAG systems retrieve relevant documents."

    token_count = counter.count(text)

    print("\nText:", text)
    print("Token count:", token_count)

    assert token_count > 0