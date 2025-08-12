# backend/agents/ConversationalShoppingAgent.py

import time
from agents.query_understanding_agent import QueryUnderstandingAgent
from agents.simple_scraperapi_agent import SimpleScraperAPIAgent


class ConversationalShoppingAgent:
    def __init__(self):
        self.query_agent = QueryUnderstandingAgent()
        self.search_agent = SimpleScraperAPIAgent()
        self.context = {}  # Holds evolving user preferences

    def update_context(self, new_data):
        """Merge new understanding with prior preferences."""
        for key, value in new_data.items():
            if value:
                self.context[key] = value

    async def ask(self, user_input):
        """Main method for handling a single user input."""
        print(f"\n[USER] {user_input}")

        # 1. Understand the user's intent
        parsed = self.query_agent.parse(user_input)
        print(f"[DEBUG] Parsed: {parsed}")
        self.update_context(parsed)

        # 2. Search based on updated context
        search_results = await self.search_agent.search(self.context)
        print(f"[DEBUG] Showing {len(search_results)} results")

        # 3. Return a list of 9 items to the frontend
        return search_results[:9]  # each result: {title, image, link, etc.}

    async def process_feedback(self, feedback):
        """Process user feedback and return refined results."""
        print(f"\n[FEEDBACK] {feedback}")
        
        # Analyze feedback type
        feedback_type = self._analyze_feedback(feedback)
        print(f"[DEBUG] Feedback type: {feedback_type}")
        
        if feedback_type == "positive":
            # User likes the results, return current results
            search_results = await self.search_agent.search(self.context)
            return search_results[:9]
        elif feedback_type == "negative":
            # User doesn't like results, broaden search
            self._broaden_search_criteria()
        elif feedback_type == "refinement":
            # User wants specific changes
            self._apply_refinement(feedback)
        else:
            # Unclear feedback, try to clarify
            self._broaden_search_criteria()
        
        # Search with updated context
        search_results = await self.search_agent.search(self.context)
        print(f"[DEBUG] Showing {len(search_results)} refined results")
        
        return search_results[:9]

    def _analyze_feedback(self, feedback):
        """Analyze user feedback to determine type."""
        feedback_lower = feedback.lower().strip()
        
        # Positive feedback
        positive_indicators = ['yes', 'love', 'perfect', 'great', 'good', 'like', 'want', 'choose', 'select']
        if any(indicator in feedback_lower for indicator in positive_indicators):
            return "positive"
        
        # Negative feedback
        negative_indicators = ['no', 'not', "don't", 'hate', 'bad', 'wrong', 'different', 'try again']
        if any(indicator in feedback_lower for indicator in negative_indicators):
            return "negative"
        
        # Refinement feedback
        refinement_indicators = ['more', 'less', 'cheaper', 'expensive', 'modern', 'traditional', 'color', 'style', 'size']
        if any(indicator in feedback_lower for indicator in refinement_indicators):
            return "refinement"
        
        # Unclear feedback
        return "unclear"

    def _apply_refinement(self, feedback):
        """Apply specific refinements to the search context."""
        feedback_lower = feedback.lower()
        
        # Color refinements
        colors = ['red', 'blue', 'green', 'black', 'white', 'pink', 'purple', 'yellow', 'orange', 'brown', 'gray', 'gold', 'silver']
        for color in colors:
            if color in feedback_lower:
                self.context['color'] = color
                break
        
        # Style refinements
        if 'modern' in feedback_lower:
            self.context['style'] = 'modern'
        elif 'traditional' in feedback_lower or 'classic' in feedback_lower:
            self.context['style'] = 'traditional'
        elif 'casual' in feedback_lower:
            self.context['style'] = 'casual'
        elif 'formal' in feedback_lower or 'elegant' in feedback_lower:
            self.context['style'] = 'formal'
        
        # Budget refinements
        if 'cheaper' in feedback_lower or 'less expensive' in feedback_lower:
            # Reduce budget by 20%
            if 'budget' in self.context and self.context['budget']:
                try:
                    current_budget = int(self.context['budget'].replace('$', '').replace(',', ''))
                    self.context['budget'] = f"${int(current_budget * 0.8)}"
                except:
                    self.context['budget'] = "$100"
        elif 'expensive' in feedback_lower or 'luxury' in feedback_lower:
            # Increase budget by 50%
            if 'budget' in self.context and self.context['budget']:
                try:
                    current_budget = int(self.context['budget'].replace('$', '').replace(',', ''))
                    self.context['budget'] = f"${int(current_budget * 1.5)}"
                except:
                    self.context['budget'] = "$500"

    def _broaden_search_criteria(self):
        """Broaden search criteria when user is not satisfied."""
        # Remove specific constraints to get more variety
        if 'color' in self.context:
            del self.context['color']
        if 'style' in self.context:
            del self.context['style']
        if 'budget' in self.context:
            # Increase budget range
            try:
                current_budget = int(self.context['budget'].replace('$', '').replace(',', ''))
                self.context['budget'] = f"${int(current_budget * 1.5)}"
            except:
                self.context['budget'] = "$500"

    async def run_conversation(self):
        """Interactive loop for testing in CLI (optional)"""
        print("Welcome to Vivraa AI Stylist!")
        while True:
            user_input = input("\nYou: ")
            if user_input.lower() in ['exit', 'quit', 'done']:
                print("Exiting the stylist loop.")
                break
            results = await self.ask(user_input)
            for idx, item in enumerate(results, 1):
                print(f"{idx}. {item.get('title', 'No title')} – {item.get('url', 'No URL')}")
            time.sleep(1)
