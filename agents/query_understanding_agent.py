# backend/agents/query_understanding_agent.py

import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


class QueryUnderstandingAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4",  # You can switch to "gpt-3.5-turbo" if needed
            temperature=0.4
        )

        self.prompt = ChatPromptTemplate.from_template("""
You are a fashion shopping assistant. A user will describe what they are looking for in natural language.
Extract the search criteria as structured JSON with the following keys:
- event
- type (e.g., lehenga, saree, kurta)
- color
- budget
- style
- fabric (if specified)

If a value is missing, return null for it. Only return valid JSON. 

User query: "{user_input}"
        """)

        self.parser = JsonOutputParser()

    def parse(self, user_input: str) -> dict:
        chain = self.prompt | self.llm | self.parser
        return chain.invoke({"user_input": user_input})
