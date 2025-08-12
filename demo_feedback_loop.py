#!/usr/bin/env python3
"""
Demo script for the iterative feedback loop functionality.
This script demonstrates the feedback system without requiring API keys.
"""

def demo_feedback_loop():
    """Demonstrate the feedback loop flow."""
    
    print("🔄 Iterative Feedback Loop Demo")
    print("=" * 50)
    
    # Simulate the conversation flow
    print("\n1. Initial User Query:")
    user_query = "I need a red lehenga for a wedding under $300"
    print(f"   User: '{user_query}'")
    
    print("\n2. Agent Response:")
    print("   [AGENT] I found 9 red lehengas for weddings under $300:")
    print("   1. Red Wedding Lehenga Choli Set - $250")
    print("   2. Traditional Red Bridal Lehenga - $280")
    print("   3. Modern Red Wedding Dress - $295")
    print("   ... (6 more items)")
    print("   [AGENT] Are any of these close to what you had in mind? You can say 'yes' if you like any, 'no' if you want to try something different, or tell me what you'd like to change (like 'more modern' or 'different color').")
    
    print("\n3. User Feedback (Refinement):")
    feedback1 = "more traditional"
    print(f"   User: '{feedback1}'")
    
    print("\n4. Agent Response (Refinement Applied):")
    print("   [AGENT] I've refined the search based on your feedback. Here are 9 updated options:")
    print("   1. Traditional Red Wedding Lehenga - $260")
    print("   2. Classic Red Bridal Dress - $275")
    print("   3. Heritage Red Lehenga Set - $290")
    print("   ... (6 more traditional items)")
    print("   [AGENT] How about these options? Say 'yes' if you like any, 'no' for different options, or tell me what to adjust.")
    
    print("\n5. User Feedback (Positive):")
    feedback2 = "yes, I like the second one"
    print(f"   User: '{feedback2}'")
    
    print("\n6. Agent Response (Success):")
    print("   [AGENT] Great! I'm glad you found something you like. You can now select your preferred item.")
    
    print("\n" + "=" * 50)
    print("✅ Feedback Loop Complete!")
    
    print("\n📋 Feedback Types Supported:")
    print("   ✅ Positive: 'yes', 'love it', 'perfect', 'great'")
    print("   ✅ Negative: 'no', 'not what I want', 'different'")
    print("   ✅ Refinement: 'more modern', 'cheaper', 'red color', 'show me gold ones'")
    print("   ✅ Unclear: 'maybe', 'I don't know' (agent asks for clarification)")
    
    print("\n🔄 Loop Behavior:")
    print("   • Positive feedback → Ends loop, user can select item")
    print("   • Negative feedback → Broadens search criteria, shows new options")
    print("   • Refinement → Applies specific changes, shows refined results")
    print("   • Unclear feedback → Asks for clarification")
    
    print("\n🎯 Context Tracking:")
    print("   • Maintains user preferences across iterations")
    print("   • Builds refinement history")
    print("   • Adapts search strategy based on feedback count")


def demo_feedback_analysis():
    """Demonstrate feedback analysis examples."""
    
    print("\n🧠 Feedback Analysis Examples:")
    print("=" * 40)
    
    # Create a simple feedback analyzer for demo
    def analyze_feedback_demo(feedback):
        feedback_lower = feedback.lower()
        
        # Positive indicators
        positive = ['yes', 'y', 'yeah', 'yep', 'sure', 'good', 'great', 'perfect', 'love', 'like', 'awesome', 'amazing']
        if any(indicator in feedback_lower for indicator in positive):
            return "positive"
        
        # Refinement indicators
        refinement = ['more', 'less', 'different', 'change', 'want', 'prefer', 'modern', 'traditional', 'gold', 'silver', 'red', 'blue', 'green', 'black', 'white', 'cheaper', 'expensive', 'show me', 'can you show']
        if any(indicator in feedback_lower for indicator in refinement):
            return "refinement"
        
        # Negative indicators
        negative = ['no', 'n', 'nope', 'not', "don't like", "don't want", 'bad', 'wrong']
        if any(indicator in feedback_lower for indicator in negative):
            return "negative"
        
        # Unclear indicators
        unclear = ['maybe', 'i don\'t know', 'not sure', 'perhaps']
        if any(indicator in feedback_lower for indicator in unclear):
            return "unclear"
        
        return "unclear"
    
    # Test cases
    test_cases = [
        ("yes", "positive"),
        ("no", "negative"),
        ("more modern", "refinement"),
        ("I want something cheaper", "refinement"),
        ("different color", "refinement"),
        ("maybe", "unclear"),
        ("I don't know", "unclear"),
        ("love it", "positive"),
        ("not what I'm looking for", "negative"),
        ("can you show me gold ones", "refinement")
    ]
    
    for feedback, expected in test_cases:
        result = analyze_feedback_demo(feedback)
        status = "✅" if result == expected else "❌"
        print(f"{status} '{feedback}' → {result}")


if __name__ == "__main__":
    demo_feedback_loop()
    demo_feedback_analysis() 