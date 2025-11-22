"""
Module 8: Uncertainty Estimation
Learn: Measure and visualize uncertainty in LLM responses using token probabilities and sampling
"""

import math
from collections import defaultdict
from llama_cpp import Llama
from config import MODEL_PATH, check_model_exists, print_section


def calculate_entropy(probs):
    """
    Calculate Shannon entropy for a probability distribution
    Higher entropy = more uncertainty
    
    Args:
        probs: Dictionary of {token: probability}
    
    Returns:
        float: Entropy value (higher = more uncertain)
    """
    entropy = 0.0
    for prob in probs.values():
        if prob > 0:
            entropy -= prob * math.log2(prob)
    return entropy


def get_top_tokens(logprobs_data, top_k=5):
    """
    Extract top-k tokens and their probabilities from logprobs
    
    Args:
        logprobs_data: Logprobs dictionary from model output
        top_k: Number of top tokens to return
    
    Returns:
        dict: {token: probability}
    """
    if not logprobs_data or 'top_logprobs' not in logprobs_data:
        return {}
    
    top_logprobs = logprobs_data['top_logprobs'][0]
    # Convert log probabilities to probabilities
    probs = {token: math.exp(logprob) for token, logprob in top_logprobs.items()}
    
    # Sort by probability and take top_k
    sorted_probs = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:top_k]
    return dict(sorted_probs)


def visualize_token_uncertainty(token, probs, entropy):
    """
    Create a visual representation of token-level uncertainty
    
    Args:
        token: The selected token
        probs: Dictionary of {token: probability}
        entropy: Calculated entropy value
    """
    print(f"\n  Token: '{token}'")
    print(f"  Entropy: {entropy:.3f} {'(LOW uncertainty)' if entropy < 1.0 else '(HIGH uncertainty)' if entropy > 2.0 else '(MEDIUM uncertainty)'}")
    print(f"  Top alternatives:")
    
    for alt_token, prob in list(probs.items())[:5]:
        bar_length = int(prob * 50)  # Scale to 50 chars max
        bar = '█' * bar_length + '░' * (50 - bar_length)
        print(f"    '{alt_token:15s}' {bar} {prob:.1%}")


def measure_response_consistency(llm, prompt, num_samples=5, max_tokens=50):
    """
    Generate multiple responses to measure consistency/uncertainty
    
    Args:
        llm: Loaded Llama model
        prompt: Input prompt
        num_samples: Number of responses to generate
        max_tokens: Maximum tokens per response
    
    Returns:
        list: Generated responses
    """
    responses = []
    print(f"\n  Generating {num_samples} responses with temperature=0.8...")
    
    for i in range(num_samples):
        output = llm(
            prompt,
            max_tokens=max_tokens,
            temperature=0.8,  # Higher temperature for diversity
            stream=False
        )
        response = output['choices'][0]['text'].strip()
        responses.append(response)
        print(f"  [{i+1}] {response[:80]}{'...' if len(response) > 80 else ''}")
    
    return responses


def calculate_response_diversity(responses):
    """
    Calculate diversity score based on unique responses
    
    Args:
        responses: List of generated responses
    
    Returns:
        tuple: (diversity_score, unique_count)
    """
    unique_responses = set(responses)
    diversity_score = len(unique_responses) / len(responses)
    return diversity_score, len(unique_responses)


def visualize_uncertainty_bar(uncertainty_score, label="Overall Uncertainty"):
    """
    Create a visual bar representation of uncertainty
    
    Args:
        uncertainty_score: Float between 0 and 1
        label: Description of the uncertainty metric
    """
    bar_length = int(uncertainty_score * 50)
    bar = '█' * bar_length + '░' * (50 - bar_length)
    
    if uncertainty_score < 0.3:
        level = "LOW"
        color = "🟢"
    elif uncertainty_score < 0.7:
        level = "MEDIUM"
        color = "🟡"
    else:
        level = "HIGH"
        color = "🔴"
    
    print(f"\n  {label}: {color} {level}")
    print(f"  {bar} {uncertainty_score:.1%}")


def main():
    print("=== Module 8: Uncertainty Estimation ===\n")
    
    check_model_exists()
    
    print("Loading model with logprobs support...")
    llm = Llama(
        model_path=str(MODEL_PATH),
        n_ctx=2048,
        verbose=False,
        logits_all=True  # Enable logprobs extraction
    )
    print("✓ Model loaded\n")
    
    # ============================================================
    # Part 1: Token-Level Uncertainty with Logprobs
    # ============================================================
    print_section("Part 1: Token-Level Uncertainty Analysis")
    
    prompt = "The capital of France is"
    print(f"Prompt: '{prompt}'")
    print("\nGenerating response with probability analysis...\n")
    
    # Generate with logprobs to see token probabilities
    stream = llm(
        prompt,
        max_tokens=20,
        temperature=0.7,
        stream=True,
        logprobs=5  # Get top 5 token probabilities
    )
    
    print("Response with token-level uncertainty:")
    print("-" * 70)
    
    full_response = ""
    token_count = 0
    
    for chunk in stream:
        if 'choices' in chunk and len(chunk['choices']) > 0:
            choice = chunk['choices'][0]
            token = choice.get('text', '')
            
            if token:
                full_response += token
                print(token, end="", flush=True)
                
                # Get probability information
                logprobs_data = choice.get('logprobs')
                if logprobs_data and token_count < 5:  # Show details for first 5 tokens
                    top_probs = get_top_tokens(logprobs_data, top_k=5)
                    if top_probs:
                        entropy = calculate_entropy(top_probs)
                        visualize_token_uncertainty(token, top_probs, entropy)
                
                token_count += 1
    
    print("\n" + "-" * 70)
    print(f"\n✓ Generated {token_count} tokens")
    
    # ============================================================
    # Part 2: Response Consistency Analysis
    # ============================================================
    print_section("Part 2: Response Consistency Analysis")
    
    test_prompt = "What is 2+2?"
    print(f"Prompt: '{test_prompt}'")
    
    responses = measure_response_consistency(llm, test_prompt, num_samples=5, max_tokens=30)
    
    diversity_score, unique_count = calculate_response_diversity(responses)
    
    print(f"\n  Unique responses: {unique_count}/{len(responses)}")
    visualize_uncertainty_bar(diversity_score, "Response Diversity")
    
    if diversity_score < 0.3:
        print("\n  ✓ High consistency - Model is confident about this answer")
    elif diversity_score < 0.7:
        print("\n  ⚠ Moderate consistency - Some uncertainty present")
    else:
        print("\n  ⚠ Low consistency - Model shows high uncertainty")
    
    # ============================================================
    # Part 3: Comparative Uncertainty - Known vs Unknown
    # ============================================================
    print_section("Part 3: Comparative Uncertainty Analysis")
    
    # Test with factual question (low uncertainty expected)
    factual_prompt = "The Earth orbits around the"
    print(f"\n1. Factual Question (Expected: LOW uncertainty)")
    print(f"   Prompt: '{factual_prompt}'")
    
    factual_responses = measure_response_consistency(
        llm, factual_prompt, num_samples=5, max_tokens=10
    )
    factual_diversity, _ = calculate_response_diversity(factual_responses)
    visualize_uncertainty_bar(factual_diversity, "Factual Uncertainty")
    
    # Test with creative question (high uncertainty expected)
    creative_prompt = "A creative name for a robot pet would be"
    print(f"\n2. Creative Question (Expected: HIGH uncertainty)")
    print(f"   Prompt: '{creative_prompt}'")
    
    creative_responses = measure_response_consistency(
        llm, creative_prompt, num_samples=5, max_tokens=10
    )
    creative_diversity, _ = calculate_response_diversity(creative_responses)
    visualize_uncertainty_bar(creative_diversity, "Creative Uncertainty")
    
    # ============================================================
    # Summary
    # ============================================================
    print_section("Summary: Understanding Uncertainty")
    
    print("""
  Key Concepts:
  
  1. Token-Level Uncertainty (Entropy):
     - Measures uncertainty for each generated token
     - Low entropy = Model is confident about next token
     - High entropy = Multiple plausible options
  
  2. Response Consistency:
     - Multiple samples reveal uncertainty
     - Similar responses = High confidence
     - Diverse responses = High uncertainty
  
  3. Use Cases:
     - Factual queries: Expect low uncertainty
     - Creative tasks: Expect high uncertainty
     - Hallucination detection: High uncertainty may indicate unreliable info
  
  4. Practical Applications:
     - Flag uncertain predictions for human review
     - Adjust confidence thresholds for different tasks
     - Improve prompt engineering based on uncertainty patterns
    """)
    
    print("\n✓ Module 8 complete")


if __name__ == "__main__":
    main()
