"""
Advanced LLM Integration for Sentiment Analysis.
Uses OpenAI API for sophisticated sentiment and outcome analysis.
"""

from typing import Optional, Dict, List
import os

# Optional OpenAI import
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None


class LLMSentimentAnalyzer:
    """Advanced LLM-based sentiment and outcome analysis."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize LLM sentiment analyzer.
        
        Args:
            api_key: OpenAI API key
            model: OpenAI model to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        if OPENAI_AVAILABLE and self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None
    
    def is_configured(self) -> bool:
        """Check if LLM is configured."""
        return self.client is not None
    
    def analyze_sentiment_advanced(self, text: str) -> Dict[str, any]:
        """
        Advanced sentiment analysis using LLM.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with sentiment analysis results
        """
        if not self.client:
            # Fallback to simple analysis
            return self._simple_sentiment_analysis(text)
        
        try:
            prompt = f"""Analyze the following text and determine:
1. Is this a question (seeking help) or a solution (providing help)?
2. What is the sentiment score from -1 (question/help-seeking) to 1 (solution/help-providing)?
3. If it's a solution, how successful/resolved does it seem (0 to 1)?

Text: "{text}"

Respond in JSON format:
{{
    "type": "question" or "solution",
    "sentiment_score": -1.0 to 1.0,
    "outcome_score": 0.0 to 1.0,
    "confidence": 0.0 to 1.0
}}"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing technical conversations to distinguish questions from solutions."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            import json
            result_text = response.choices[0].message.content
            # Try to parse JSON from response
            try:
                # Extract JSON from response
                if "{" in result_text:
                    json_start = result_text.index("{")
                    json_end = result_text.rindex("}") + 1
                    result = json.loads(result_text[json_start:json_end])
                else:
                    raise ValueError("No JSON in response")
            except:
                # Fallback parsing
                result = self._parse_llm_response(result_text)
            
            return {
                "sentiment_score": float(result.get("sentiment_score", 0.0)),
                "outcome_score": float(result.get("outcome_score", 0.5)),
                "type": result.get("type", "discussion"),
                "confidence": float(result.get("confidence", 0.7))
            }
        
        except Exception as e:
            print(f"LLM analysis error: {e}")
            return self._simple_sentiment_analysis(text)
    
    def _parse_llm_response(self, text: str) -> Dict:
        """Parse LLM response text into structured data."""
        result = {
            "sentiment_score": 0.0,
            "outcome_score": 0.5,
            "type": "discussion",
            "confidence": 0.7
        }
        
        text_lower = text.lower()
        
        if "solution" in text_lower:
            result["type"] = "solution"
            result["sentiment_score"] = 0.8
        elif "question" in text_lower:
            result["type"] = "question"
            result["sentiment_score"] = -0.5
        
        # Try to extract numbers
        import re
        sentiment_match = re.search(r'sentiment[_\s]*score[:\s]*([-]?[\d.]+)', text_lower)
        if sentiment_match:
            result["sentiment_score"] = float(sentiment_match.group(1))
        
        outcome_match = re.search(r'outcome[_\s]*score[:\s]*([\d.]+)', text_lower)
        if outcome_match:
            result["outcome_score"] = float(outcome_match.group(1))
        
        return result
    
    def _simple_sentiment_analysis(self, text: str) -> Dict[str, any]:
        """Simple fallback sentiment analysis."""
        from utils.expertise_engine import analyze_sentiment
        
        sentiment_score = analyze_sentiment(text)
        
        # Determine type
        interaction_type = "solution" if sentiment_score > 0.3 else "question" if sentiment_score < -0.3 else "discussion"
        
        return {
            "sentiment_score": sentiment_score,
            "outcome_score": 0.8 if interaction_type == "solution" else 0.5,
            "type": interaction_type,
            "confidence": 0.6
        }
    
    def extract_solution_summary_advanced(self, interactions: List[Dict]) -> List[str]:
        """
        Extract solution summaries using LLM.
        
        Args:
            interactions: List of interaction dictionaries
        
        Returns:
            List of summary strings
        """
        if not self.client or len(interactions) == 0:
            return []
        
        # Filter to solution-type interactions
        solutions = [i for i in interactions if i.get("type") == "solution" or i.get("sentiment_score", 0) > 0.3]
        solutions = solutions[:5]  # Limit to top 5
        
        if not solutions:
            return []
        
        try:
            # Build prompt with solutions
            solutions_text = "\n\n".join([
                f"Solution {idx+1}:\n{i.get('content', '')[:200]}"
                for idx, i in enumerate(solutions)
            ])
            
            prompt = f"""Summarize the following solutions into 3 concise bullet points. 
Each bullet should be a key insight or solution approach.

Solutions:
{solutions_text}

Provide exactly 3 bullet points, each on a new line starting with "-"."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at summarizing technical solutions concisely."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=200
            )
            
            summary_text = response.choices[0].message.content
            
            # Extract bullet points
            bullets = []
            for line in summary_text.split("\n"):
                line = line.strip()
                if line.startswith("-") or line.startswith("•"):
                    bullets.append(line.lstrip("-•").strip())
            
            return bullets[:3]  # Return up to 3 bullets
        
        except Exception as e:
            print(f"LLM summary error: {e}")
            return []
