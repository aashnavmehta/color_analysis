import os
from typing import List, Dict, Tuple
from dotenv import load_dotenv
from agents.query_understanding_agent import QueryUnderstandingAgent
from agents.product_extractor_agent import ProductExtractorAgent

# Load environment variables
load_dotenv()

class ConversationalShoppingAgent:
    """
    Main conversational agent for voice-based personalized shopping.
    
    Flow:
    1. User speaks a request (speech → text conversion handled externally)
    2. LLM parses the request into structured data
    3. Agent uses Tavily to find 9 relevant product links
    4. Shows 9 options in grid layout (handled by frontend)
    5. User gives feedback → loop continues until they're happy
    6. Ends when user picks an item
    """
    
    def __init__(self):
        self.query_agent = QueryUnderstandingAgent()
        self.search_agent = ProductExtractorAgent()
        self.context = {}  # Holds evolving user preferences
        self.conversation_history = []  # Track conversation for context
        self.current_results = []  # Store current search results
        self.feedback_count = 0  # Track number of feedback iterations
        
    def update_context(self, new_data: Dict):
        """Merge new understanding with prior preferences."""
        for key, value in new_data.items():
            if value is not None:
                self.context[key] = value
                
    def add_to_history(self, user_input: str, results: List[Dict], interaction_type: str = "search"):
        """Add interaction to conversation history."""
        self.conversation_history.append({
            'user_input': user_input,
            'context': self.context.copy(),
            'results': results,
            'interaction_type': interaction_type,
            'feedback_count': self.feedback_count
        })
    
    def process_user_input(self, user_input: str) -> Dict:
        """
        Main method for handling a single user input.
        
        Args:
            user_input: Natural language input from user (e.g., "I need a lehenga for a wedding under $300")
            
        Returns:
            Dict containing:
            - parsed_query: Structured data from user input
            - search_results: List of 9 items with title, image_url, url, price
            - context: Current user preferences
            - needs_feedback: Boolean indicating if feedback is expected
        """
        print(f"\n[USER] {user_input}")
        
        # 1. Understand the user's intent
        parsed = self.query_agent.parse(user_input)
        print(f"[DEBUG] Parsed: {parsed}")
        self.update_context(parsed)
        
        # 2. Search based on updated context
        search_results = self.search_agent.search(self.context)
        print(f"[DEBUG] Found {len(search_results)} results")
        
        # 3. Store current results and reset feedback count
        self.current_results = search_results
        self.feedback_count = 0
        
        # 4. Add to conversation history
        self.add_to_history(user_input, search_results, "initial_search")
        
        # 5. Return structured response
        return {
            'parsed_query': parsed,
            'search_results': search_results,
            'context': self.context.copy(),
            'conversation_history': self.conversation_history,
            'needs_feedback': True,
            'feedback_prompt': self._generate_feedback_prompt()
        }
    
    def process_feedback(self, user_feedback: str) -> Dict:
        """
        Process user feedback and refine search results.
        
        Args:
            user_feedback: User's feedback (e.g., "yes", "no", "more modern", "more gold")
            
        Returns:
            Dict containing updated search results and feedback status
        """
        print(f"\n[USER FEEDBACK] {user_feedback}")
        
        # Determine feedback type and update context
        feedback_type, refinement = self._analyze_feedback(user_feedback)
        
        if feedback_type == "positive":
            # User likes the results
            return {
                'search_results': self.current_results,
                'context': self.context.copy(),
                'needs_feedback': False,
                'feedback_type': 'positive',
                'message': "Great! I'm glad you found something you like. You can now select your preferred item."
            }
        
        elif feedback_type == "negative":
            # User doesn't like any results, try different approach
            self._broaden_search_criteria()
            search_results = self.search_agent.search(self.context)
            self.current_results = search_results
            self.feedback_count += 1
            
            self.add_to_history(user_feedback, search_results, "negative_feedback")
            
            return {
                'search_results': search_results,
                'context': self.context.copy(),
                'needs_feedback': True,
                'feedback_type': 'negative',
                'feedback_prompt': self._generate_feedback_prompt(),
                'message': f"I've tried a different approach. Here are {len(search_results)} new options:"
            }
        
        elif feedback_type == "refinement":
            # User wants specific refinements
            self._apply_refinement(refinement)
            search_results = self.search_agent.search(self.context)
            self.current_results = search_results
            self.feedback_count += 1
            
            self.add_to_history(user_feedback, search_results, "refinement")
            
            return {
                'search_results': search_results,
                'context': self.context.copy(),
                'needs_feedback': True,
                'feedback_type': 'refinement',
                'feedback_prompt': self._generate_feedback_prompt(),
                'message': f"I've refined the search based on your feedback. Here are {len(search_results)} updated options:"
            }
        
        else:
            # Unclear feedback, ask for clarification
            return {
                'search_results': self.current_results,
                'context': self.context.copy(),
                'needs_feedback': True,
                'feedback_type': 'unclear',
                'feedback_prompt': "I didn't quite understand. Could you please say 'yes' if you like any of these, 'no' if you want to try something different, or tell me what you'd like to change (like 'more modern' or 'different color')?",
                'message': "I need a bit more clarification on your feedback."
            }
    
    def _analyze_feedback(self, feedback: str) -> Tuple[str, str]:
        """
        Analyze user feedback to determine type and extract refinements.
        
        Returns:
            Tuple of (feedback_type, refinement)
            feedback_type: 'positive', 'negative', 'refinement', 'unclear'
            refinement: specific refinement text (if applicable)
        """
        feedback_lower = feedback.lower().strip()
        
        # Positive feedback indicators
        positive_indicators = ['yes', 'y', 'yeah', 'yep', 'sure', 'good', 'great', 'perfect', 'love', 'like', 'awesome', 'amazing']
        if any(indicator in feedback_lower for indicator in positive_indicators):
            return "positive", ""
        
        # Refinement indicators (specific changes requested) - check these BEFORE negative
        refinement_indicators = ['more', 'less', 'different', 'change', 'want', 'prefer', 'modern', 'traditional', 'gold', 'silver', 'red', 'blue', 'green', 'black', 'white', 'pink', 'purple', 'orange', 'yellow', 'brown', 'gray', 'cheaper', 'expensive', 'budget', 'luxury', 'simple', 'elaborate', 'heavy', 'light', 'formal', 'casual', 'show me', 'can you show']
        if any(indicator in feedback_lower for indicator in refinement_indicators):
            return "refinement", feedback
        
        # Negative feedback indicators
        negative_indicators = ['no', 'n', 'nope', 'not', "don't like", "don't want", 'bad', 'wrong']
        if any(indicator in feedback_lower for indicator in negative_indicators):
            return "negative", ""
        
        # Unclear feedback
        unclear_indicators = ['maybe', 'i don\'t know', 'not sure', 'perhaps', 'i don\'t know']
        if any(indicator in feedback_lower for indicator in unclear_indicators):
            return "unclear", ""
        
        # Check for "show me" or "can you show" patterns for refinements
        if 'show me' in feedback_lower or 'can you show' in feedback_lower:
            return "refinement", feedback
        
        # Default to unclear if we can't determine
        return "unclear", ""
    
    def _apply_refinement(self, refinement: str):
        """Apply user refinement to the search context."""
        refinement_lower = refinement.lower()
        
        # Color refinements
        colors = ['red', 'blue', 'green', 'black', 'white', 'pink', 'purple', 'orange', 'yellow', 'brown', 'gray', 'gold', 'silver', 'navy', 'maroon', 'burgundy', 'emerald', 'teal', 'coral', 'peach']
        for color in colors:
            if color in refinement_lower:
                self.context['color'] = color
                break
        
        # Style refinements
        if 'modern' in refinement_lower:
            self.context['style'] = 'modern'
        elif 'traditional' in refinement_lower or 'classic' in refinement_lower:
            self.context['style'] = 'traditional'
        elif 'simple' in refinement_lower or 'minimal' in refinement_lower:
            self.context['style'] = 'simple'
        elif 'elaborate' in refinement_lower or 'detailed' in refinement_lower:
            self.context['style'] = 'elaborate'
        
        # Budget refinements
        if 'cheaper' in refinement_lower or 'less expensive' in refinement_lower:
            # Reduce budget by 20%
            if self.context.get('budget'):
                current_budget = self.context['budget']
                if '$' in current_budget:
                    try:
                        amount = float(current_budget.replace('$', '').replace(',', ''))
                        new_amount = amount * 0.8
                        self.context['budget'] = f"${new_amount:.0f}"
                    except:
                        pass
        
        # Add the refinement as a general preference
        if 'refinements' not in self.context:
            self.context['refinements'] = []
        self.context['refinements'].append(refinement)
    
    def _broaden_search_criteria(self):
        """Broaden search criteria when user doesn't like current results."""
        # Remove some constraints to get more variety
        if 'style' in self.context:
            del self.context['style']
        if 'color' in self.context:
            del self.context['color']
        if 'refinements' in self.context:
            del self.context['refinements']
    
    def _generate_feedback_prompt(self) -> str:
        """Generate appropriate feedback prompt based on context."""
        if self.feedback_count == 0:
            return "Are any of these close to what you had in mind? You can say 'yes' if you like any, 'no' if you want to try something different, or tell me what you'd like to change (like 'more modern' or 'different color')."
        elif self.feedback_count == 1:
            return "How about these options? Say 'yes' if you like any, 'no' for different options, or tell me what to adjust."
        else:
            return "Here are more options. What do you think? You can say 'yes' if you like any, or tell me what to change."
    
    def get_context_summary(self) -> str:
        """Get a human-readable summary of current user preferences."""
        if not self.context:
            return "No preferences set yet."
        
        summary_parts = []
        if self.context.get('type'):
            summary_parts.append(f"Product: {self.context['type']}")
        if self.context.get('event'):
            summary_parts.append(f"Event: {self.context['event']}")
        if self.context.get('color'):
            summary_parts.append(f"Color: {self.context['color']}")
        if self.context.get('budget'):
            summary_parts.append(f"Budget: {self.context['budget']}")
        if self.context.get('style'):
            summary_parts.append(f"Style: {self.context['style']}")
        if self.context.get('refinements'):
            summary_parts.append(f"Refinements: {', '.join(self.context['refinements'])}")
            
        return ", ".join(summary_parts)
    
    def reset_context(self):
        """Reset user preferences and conversation history."""
        self.context = {}
        self.conversation_history = []
        self.current_results = []
        self.feedback_count = 0
        print("[DEBUG] Context reset")


def main():
    """Test the conversational agent in CLI mode with feedback loop."""
    agent = ConversationalShoppingAgent()
    
    print("🎤 Welcome to Voice-Based Shopping Assistant!")
    print("Type 'exit' to quit, 'reset' to clear preferences")
    print("=" * 50)
    
    while True:
        user_input = input("\nYou: ").strip()
        
        if user_input.lower() in ['exit', 'quit', 'done']:
            print("Thank you for using the shopping assistant!")
            break
            
        if user_input.lower() == 'reset':
            agent.reset_context()
            continue
            
        if not user_input:
            continue
            
        try:
            # Check if this is feedback or new search
            if agent.current_results and agent.feedback_count >= 0:
                # Process as feedback
                response = agent.process_feedback(user_input)
                
                # Display message
                if response.get('message'):
                    print(f"\n[AGENT] {response['message']}")
                
                # Display results
                results = response['search_results']
                if results:
                    print(f"\n[RESULTS] Found {len(results)} items:")
                    for idx, item in enumerate(results, 1):
                        price_info = f" - {item['price']}" if item.get('price') else ""
                        print(f"{idx}. {item['title']}{price_info}")
                        print(f"   📷 {item['image_url']}")
                        print(f"   🔗 {item['url']}")
                        print()
                    
                    # Ask for feedback if needed
                    if response.get('needs_feedback'):
                        print(f"\n[AGENT] {response['feedback_prompt']}")
                else:
                    print("\n[RESULTS] No items found. Try adjusting your search criteria.")
                    
                # If user confirmed they like something, end the loop
                if not response.get('needs_feedback'):
                    print("\n[AGENT] Perfect! You can now select your preferred item from the results above.")
                    agent.reset_context()  # Reset for next search
                    
            else:
                # Process as new search
                response = agent.process_user_input(user_input)
                
                # Display current context
                print(f"\n[CONTEXT] {agent.get_context_summary()}")
                
                # Display results
                results = response['search_results']
                if results:
                    print(f"\n[RESULTS] Found {len(results)} items:")
                    for idx, item in enumerate(results, 1):
                        price_info = f" - {item['price']}" if item.get('price') else ""
                        print(f"{idx}. {item['title']}{price_info}")
                        print(f"   📷 {item['image_url']}")
                        print(f"   🔗 {item['url']}")
                        print()
                    
                    # Ask for feedback
                    if response.get('needs_feedback'):
                        print(f"\n[AGENT] {response['feedback_prompt']}")
                else:
                    print("\n[RESULTS] No items found. Try adjusting your search criteria.")
                
        except Exception as e:
            print(f"\n[ERROR] {str(e)}")
            print("Please try again with a different query.")


if __name__ == "__main__":
    main() 