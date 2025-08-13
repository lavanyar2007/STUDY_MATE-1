"""
LLM Client Module for StudyMate

Handles integration with IBM Watsonx AI for answer generation using Granite models.
Ensures responses are grounded in source documents with proper citations.
"""

import os
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass

try:
    from ibm_watsonx_ai.foundation_models import Model
    from ibm_watsonx_ai.credentials import Credentials
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
except ImportError:
    logging.warning("IBM Watsonx AI not installed. Please install with: pip install ibm-watsonx-ai")

from .pdf_processor import DocumentChunk

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    """Response from LLM with metadata."""
    answer: str
    source_chunks: List[DocumentChunk]
    confidence: float
    model_used: str


class WatsonxLLMClient:
    """
    IBM Watsonx AI client for generating grounded answers from document chunks.
    
    Features:
    - Integration with IBM Watsonx Granite models
    - Grounded answer generation with source verification
    - Academic-focused prompt engineering
    - Citation and reference handling
    """
    
    def __init__(
        self,
        api_key: str = None,
        project_id: str = None,
        url: str = None,
        model_id: str = "ibm/granite-13b-chat-v2"
    ):
        """
        Initialize Watsonx LLM client.
        
        Args:
            api_key: IBM Cloud API key
            project_id: Watsonx project ID
            url: Watsonx service URL
            model_id: Model identifier (default: Granite 13B Chat)
        """
        self.api_key = api_key or os.getenv('IBM_WATSONX_API_KEY')
        self.project_id = project_id or os.getenv('IBM_WATSONX_PROJECT_ID')
        self.url = url or os.getenv('IBM_WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
        self.model_id = model_id
        
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the Watsonx model."""
        if not self.api_key or not self.project_id:
            logger.error("IBM Watsonx credentials not provided")
            raise ValueError("Please provide IBM_WATSONX_API_KEY and IBM_WATSONX_PROJECT_ID")
        
        try:
            # Set up credentials
            credentials = Credentials(
                url=self.url,
                api_key=self.api_key
            )
            
            # Initialize model
            self.model = Model(
                model_id=self.model_id,
                credentials=credentials,
                project_id=self.project_id
            )
            
            logger.info(f"Initialized Watsonx model: {self.model_id}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Watsonx model: {str(e)}")
            raise
    
    def _create_prompt(self, question: str, context_chunks: List[DocumentChunk]) -> str:
        """
        Create a structured prompt for answer generation.
        
        Args:
            question: User's question
            context_chunks: Relevant document chunks for context
            
        Returns:
            Formatted prompt string
        """
        # Build context from chunks
        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            source_info = f"[Source {i}: Page {chunk.page_number}]"
            context_parts.append(f"{source_info}\n{chunk.text}\n")
        
        context = "\n".join(context_parts)
        
        prompt = f"""You are StudyMate, an AI academic assistant that helps students understand their study materials. Your task is to answer questions based ONLY on the provided context from uploaded academic documents.

INSTRUCTIONS:
1. Answer the question using ONLY information from the provided context
2. If the context doesn't contain enough information, say "I cannot find sufficient information in the provided documents to answer this question"
3. Be concise but comprehensive in your explanation
4. Use academic language appropriate for students
5. Reference specific sources when possible (e.g., "According to Source 1...")
6. If you mention concepts, explain them clearly for student understanding

CONTEXT FROM UPLOADED DOCUMENTS:
{context}

STUDENT QUESTION: {question}

ANSWER:"""
        
        return prompt
    
    def generate_answer(
        self,
        question: str,
        context_chunks: List[DocumentChunk],
        max_tokens: int = 500,
        temperature: float = 0.3
    ) -> LLMResponse:
        """
        Generate an answer based on question and context chunks.
        
        Args:
            question: User's question
            context_chunks: Relevant document chunks
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (lower = more focused)
            
        Returns:
            LLMResponse with answer and metadata
        """
        if not context_chunks:
            return LLMResponse(
                answer="I cannot answer this question as no relevant content was found in the uploaded documents.",
                source_chunks=[],
                confidence=0.0,
                model_used=self.model_id
            )
        
        try:
            # Create prompt
            prompt = self._create_prompt(question, context_chunks)
            
            # Set generation parameters
            params = {
                GenParams.MAX_NEW_TOKENS: max_tokens,
                GenParams.TEMPERATURE: temperature,
                GenParams.TOP_P: 0.9,
                GenParams.TOP_K: 50,
                GenParams.REPETITION_PENALTY: 1.1
            }
            
            # Generate response
            response = self.model.generate_text(prompt=prompt, params=params)
            
            # Extract answer (remove any prompt echoing)
            answer = response.strip()
            if "ANSWER:" in answer:
                answer = answer.split("ANSWER:")[-1].strip()
            
            # Calculate confidence based on response quality
            confidence = self._calculate_confidence(answer, context_chunks)
            
            return LLMResponse(
                answer=answer,
                source_chunks=context_chunks,
                confidence=confidence,
                model_used=self.model_id
            )
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return LLMResponse(
                answer=f"I encountered an error while processing your question: {str(e)}",
                source_chunks=context_chunks,
                confidence=0.0,
                model_used=self.model_id
            )
    
    def _calculate_confidence(self, answer: str, context_chunks: List[DocumentChunk]) -> float:
        """
        Calculate confidence score for the generated answer.
        
        Args:
            answer: Generated answer
            context_chunks: Source chunks used
            
        Returns:
            Confidence score between 0 and 1
        """
        # Simple heuristic-based confidence calculation
        confidence = 0.5  # Base confidence
        
        # Increase confidence if answer is substantial
        if len(answer.split()) > 20:
            confidence += 0.2
        
        # Increase confidence if answer references sources
        if any(phrase in answer.lower() for phrase in ["source", "according to", "document", "page"]):
            confidence += 0.2
        
        # Increase confidence based on number of context chunks
        if len(context_chunks) >= 3:
            confidence += 0.1
        
        # Decrease confidence for uncertain language
        uncertain_phrases = ["i cannot", "insufficient", "not enough", "unclear"]
        if any(phrase in answer.lower() for phrase in uncertain_phrases):
            confidence -= 0.3
        
        return max(0.0, min(1.0, confidence))
    
    def batch_generate(
        self,
        questions: List[str],
        context_chunks_list: List[List[DocumentChunk]]
    ) -> List[LLMResponse]:
        """
        Generate answers for multiple questions.
        
        Args:
            questions: List of questions
            context_chunks_list: List of context chunks for each question
            
        Returns:
            List of LLMResponse objects
        """
        responses = []
        
        for question, chunks in zip(questions, context_chunks_list):
            response = self.generate_answer(question, chunks)
            responses.append(response)
        
        return responses
