"""
AI System Testers
Interfaces for testing various AI systems
"""

import asyncio
import time
import logging
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod
from datetime import datetime

from anthropic import Anthropic
from openai import OpenAI

from src.core.models import AIResponse, AISystemType
from src.config.settings import (
    ANTHROPIC_API_KEY,
    OPENAI_API_KEY,
    PERPLEXITY_API_KEY,
    PRIMARY_MODEL,
    MAX_RETRIES,
    RETRY_DELAY,
    RATE_LIMIT_DELAY
)

logger = logging.getLogger(__name__)


class AISystemTester(ABC):
    """Base class for AI system testers"""

    def __init__(self, system_type: AISystemType):
        self.system_type = system_type

    @abstractmethod
    async def query(self, question: str, context: Optional[str] = None) -> AIResponse:
        """Query the AI system with a question"""
        pass

    def _create_response(self, question: str, response_text: str,
                        response_time_ms: float, metadata: Dict[str, Any],
                        sources: list = None) -> AIResponse:
        """Helper to create standardized AI response"""
        return AIResponse(
            system=self.system_type,
            question=question,
            response_text=response_text,
            timestamp=datetime.now(),
            response_time_ms=response_time_ms,
            metadata=metadata,
            sources_cited=sources or []
        )


class ClaudeTester(AISystemTester):
    """Test Claude AI via Anthropic API"""

    def __init__(self):
        super().__init__(AISystemType.CLAUDE)
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)

    async def query(self, question: str, context: Optional[str] = None) -> AIResponse:
        """Query Claude with retry logic"""
        start_time = time.time()

        # Build prompt
        prompt = question
        if context:
            prompt = f"Context about the company:\n{context}\n\nQuestion: {question}"

        last_error = None
        for attempt in range(MAX_RETRIES):
            try:
                message = self.client.messages.create(
                    model=PRIMARY_MODEL,
                    max_tokens=1024,
                    messages=[{
                        "role": "user",
                        "content": prompt
                    }]
                )

                response_text = message.content[0].text
                response_time = (time.time() - start_time) * 1000

                logger.info(f"Claude query successful (attempt {attempt + 1})")

                return self._create_response(
                    question=question,
                    response_text=response_text,
                    response_time_ms=response_time,
                    metadata={
                        "model": message.model,
                        "usage": {
                            "input_tokens": message.usage.input_tokens,
                            "output_tokens": message.usage.output_tokens
                        },
                        "stop_reason": message.stop_reason
                    }
                )

            except Exception as e:
                last_error = e
                logger.warning(f"Claude query failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAY * (attempt + 1))

        # All retries failed
        response_time = (time.time() - start_time) * 1000
        logger.error(f"Claude query failed after {MAX_RETRIES} attempts")
        return self._create_response(
            question=question,
            response_text=f"Error querying Claude: {str(last_error)}",
            response_time_ms=response_time,
            metadata={"error": str(last_error)}
        )


class ChatGPTTester(AISystemTester):
    """Test ChatGPT via OpenAI API"""

    def __init__(self):
        super().__init__(AISystemType.CHATGPT)
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment")
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    async def query(self, question: str, context: Optional[str] = None) -> AIResponse:
        """Query ChatGPT with retry logic"""
        start_time = time.time()

        # Build messages
        messages = []
        if context:
            messages.append({
                "role": "system",
                "content": f"You are answering questions about a company. Context: {context}"
            })

        messages.append({
            "role": "user",
            "content": question
        })

        last_error = None
        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4-turbo",
                    messages=messages,
                    max_tokens=1024,
                    temperature=0.3
                )

                response_text = response.choices[0].message.content
                response_time = (time.time() - start_time) * 1000

                logger.info(f"ChatGPT query successful (attempt {attempt + 1})")

                return self._create_response(
                    question=question,
                    response_text=response_text,
                    response_time_ms=response_time,
                    metadata={
                        "model": response.model,
                        "usage": {
                            "prompt_tokens": response.usage.prompt_tokens,
                            "completion_tokens": response.usage.completion_tokens,
                            "total_tokens": response.usage.total_tokens
                        },
                        "finish_reason": response.choices[0].finish_reason
                    }
                )

            except Exception as e:
                last_error = e
                logger.warning(f"ChatGPT query failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAY * (attempt + 1))

        # All retries failed
        response_time = (time.time() - start_time) * 1000
        logger.error(f"ChatGPT query failed after {MAX_RETRIES} attempts")
        return self._create_response(
            question=question,
            response_text=f"Error querying ChatGPT: {str(last_error)}",
            response_time_ms=response_time,
            metadata={"error": str(last_error)}
        )


class PerplexityTester(AISystemTester):
    """Test Perplexity AI via their API"""

    def __init__(self):
        super().__init__(AISystemType.PERPLEXITY)
        self.api_key = PERPLEXITY_API_KEY or OPENAI_API_KEY
        if not self.api_key:
            raise ValueError("PERPLEXITY_API_KEY not set in environment")
        self.base_url = "https://api.perplexity.ai"

    async def query(self, question: str, context: Optional[str] = None) -> AIResponse:
        """Query Perplexity with retry logic"""
        start_time = time.time()

        # Build prompt
        prompt = question
        if context:
            prompt = f"Context: {context}\n\nQuestion: {question}"

        last_error = None
        for attempt in range(MAX_RETRIES):
            try:
                # Using OpenAI client with Perplexity base URL
                client = OpenAI(api_key=self.api_key, base_url=self.base_url)

                response = client.chat.completions.create(
                    model="llama-3.1-sonar-large-128k-online",
                    messages=[{
                        "role": "user",
                        "content": prompt
                    }],
                    max_tokens=1024,
                )

                response_text = response.choices[0].message.content
                response_time = (time.time() - start_time) * 1000

                # Extract citations if available
                citations = []
                if hasattr(response.choices[0].message, 'citations'):
                    citations = response.choices[0].message.citations

                logger.info(f"Perplexity query successful (attempt {attempt + 1})")

                return self._create_response(
                    question=question,
                    response_text=response_text,
                    response_time_ms=response_time,
                    metadata={
                        "model": response.model,
                        "citations_count": len(citations)
                    },
                    sources=citations
                )

            except Exception as e:
                last_error = e
                logger.warning(f"Perplexity query failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAY * (attempt + 1))

        # All retries failed - return simulated response for demo
        response_time = (time.time() - start_time) * 1000
        logger.error(f"Perplexity query failed after {MAX_RETRIES} attempts")
        return self._create_response(
            question=question,
            response_text=f"[Simulated Perplexity response - API not configured properly]",
            response_time_ms=response_time,
            metadata={"error": str(last_error), "simulated": True}
        )


class SimulatedTester(AISystemTester):
    """Simulated tester for systems without API access"""

    def __init__(self, system_type: AISystemType):
        super().__init__(system_type)
        logger.warning(f"Using simulated tester for {system_type.value}")

    async def query(self, question: str, context: Optional[str] = None) -> AIResponse:
        """Simulate AI response"""
        start_time = time.time()

        # Simulate processing time
        await asyncio.sleep(0.5)

        response_text = f"[Simulated {self.system_type.value} response for: {question}]"
        response_time = (time.time() - start_time) * 1000

        return self._create_response(
            question=question,
            response_text=response_text,
            response_time_ms=response_time,
            metadata={"simulated": True}
        )


class AISystemFactory:
    """Factory for creating AI system testers"""

    @staticmethod
    def create_tester(system_type: AISystemType) -> AISystemTester:
        """Create appropriate tester for the system type"""

        if system_type == AISystemType.CLAUDE:
            try:
                return ClaudeTester()
            except ValueError as e:
                logger.warning(f"Claude API not configured: {e}")
                return SimulatedTester(system_type)

        elif system_type == AISystemType.CHATGPT:
            try:
                return ChatGPTTester()
            except ValueError as e:
                logger.warning(f"ChatGPT API not configured: {e}")
                return SimulatedTester(system_type)

        elif system_type == AISystemType.PERPLEXITY:
            try:
                return PerplexityTester()
            except ValueError as e:
                logger.warning(f"Perplexity API not configured: {e}")
                return SimulatedTester(system_type)

        else:
            # For systems without API integration, use simulated tester
            return SimulatedTester(system_type)


class MultiSystemTester:
    """Orchestrates testing across multiple AI systems"""

    def __init__(self, systems: list[AISystemType]):
        self.testers = {
            system: AISystemFactory.create_tester(system)
            for system in systems
        }

    async def test_question(self, question: str, context: Optional[str] = None,
                           runs_per_system: int = 1) -> Dict[AISystemType, list[AIResponse]]:
        """Test a question across all systems, optionally multiple times"""

        results = {}

        for system_type, tester in self.testers.items():
            responses = []

            for run_num in range(runs_per_system):
                logger.info(f"Testing {system_type.value} - run {run_num + 1}/{runs_per_system}")
                response = await tester.query(question, context)
                responses.append(response)

                # Small delay between runs
                if runs_per_system > 1 and run_num < runs_per_system - 1:
                    await asyncio.sleep(RATE_LIMIT_DELAY)

            results[system_type] = responses

            # Delay between different systems to avoid rate limits
            await asyncio.sleep(RATE_LIMIT_DELAY)

        return results

    async def test_all_questions(self, questions: list[str],
                                context: Optional[str] = None,
                                runs_per_system: int = 1) -> list[Dict]:
        """Test multiple questions across all systems"""

        all_results = []

        for i, question in enumerate(questions, 1):
            logger.info(f"Testing question {i}/{len(questions)}: {question[:50]}...")
            result = await self.test_question(question, context, runs_per_system)
            all_results.append({
                "question": question,
                "responses": result
            })

            # Delay between questions to avoid rate limits
            if i < len(questions):
                await asyncio.sleep(RATE_LIMIT_DELAY)

        return all_results
