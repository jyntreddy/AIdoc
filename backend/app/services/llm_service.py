"""LLM service using OpenAI and LangChain."""

from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.output_parsers import PydanticOutputParser, StructuredOutputParser
from pydantic import BaseModel, Field
import json

from ..core.config import settings
from ..core.logging import get_logger

logger = get_logger(__name__)


class DocumentClassificationOutput(BaseModel):
    """Structured output for document classification."""
    document_type: str = Field(description="Type of document (invoice, contract, email, etc.)")
    confidence: float = Field(description="Confidence score (0-1)")
    category: Optional[str] = Field(default=None, description="Main category")
    subcategory: Optional[str] = Field(default=None, description="Subcategory")
    tags: List[str] = Field(default_factory=list, description="Relevant tags")
    entities: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities")
    sentiment: Optional[str] = Field(default=None, description="Overall sentiment")
    summary: str = Field(description="Brief summary of the document")


class LLMService:
    """
    Service for LLM operations using OpenAI and LangChain.
    
    Features:
    - Document classification
    - Entity extraction
    - Summarization
    - Question answering
    - Structured output generation
    """

    def __init__(
        self,
        model: str = None,
        temperature: float = None,
        max_tokens: int = None
    ):
        """
        Initialize LLM service.
        
        Args:
            model: Model name
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
        """
        self.model = model or settings.OPENAI_MODEL
        self.temperature = temperature if temperature is not None else settings.OPENAI_TEMPERATURE
        self.max_tokens = max_tokens or settings.OPENAI_MAX_TOKENS
        
        self.llm = ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            api_key=settings.OPENAI_API_KEY,
        )
        
        logger.info(f"Initialized LLM service with model: {self.model}")

    async def classify_document(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> DocumentClassificationOutput:
        """
        Classify a document using LLM.
        
        Args:
            text: Document text
            metadata: Optional metadata (filename, source, etc.)
            
        Returns:
            Classification result
        """
        try:
            # Truncate text if too long
            max_text_length = 8000
            truncated_text = text[:max_text_length] if len(text) > max_text_length else text
            
            # Create parser
            parser = PydanticOutputParser(pydantic_object=DocumentClassificationOutput)
            
            # Create prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert document classifier. Analyze the document and provide a detailed classification.
                
Return your analysis in the following JSON format:
{format_instructions}

Be thorough but concise. Extract key entities like names, dates, amounts, companies, etc."""),
                ("human", """Document to classify:

{text}

Metadata: {metadata}

Provide a comprehensive classification.""")
            ])
            
            # Format prompt
            formatted_prompt = prompt.format_messages(
                format_instructions=parser.get_format_instructions(),
                text=truncated_text,
                metadata=json.dumps(metadata or {})
            )
            
            # Get response
            response = await self.llm.ainvoke(formatted_prompt)
            
            # Parse output
            result = parser.parse(response.content)
            
            logger.info(f"Document classified as: {result.document_type}")
            return result
            
        except Exception as e:
            logger.error(f"Error classifying document: {str(e)}", exc_info=True)
            # Return default classification on error
            return DocumentClassificationOutput(
                document_type="unknown",
                confidence=0.0,
                summary="Classification failed"
            )

    async def summarize_text(
        self,
        text: str,
        max_length: int = 150,
        style: str = "concise"
    ) -> str:
        """
        Generate a summary of text.
        
        Args:
            text: Text to summarize
            max_length: Maximum length of summary
            style: Summary style (concise, detailed, bullet_points)
            
        Returns:
            Summary text
        """
        try:
            style_instructions = {
                "concise": "Provide a brief, concise summary in 2-3 sentences.",
                "detailed": "Provide a detailed summary covering all key points.",
                "bullet_points": "Provide a summary as bullet points."
            }
            
            instruction = style_instructions.get(style, style_instructions["concise"])
            
            prompt = f"""Summarize the following text. {instruction}

Text:
{text[:8000]}

Summary:"""
            
            response = await self.llm.ainvoke([HumanMessage(content=prompt)])
            summary = response.content.strip()
            
            logger.info(f"Generated summary of length: {len(summary)}")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}", exc_info=True)
            return "Summary generation failed."

    async def extract_entities(
        self,
        text: str,
        entity_types: Optional[List[str]] = None
    ) -> Dict[str, List[str]]:
        """
        Extract named entities from text.
        
        Args:
            text: Input text
            entity_types: Types of entities to extract
            
        Returns:
            Dictionary of entity types to entity lists
        """
        try:
            entity_types_str = ", ".join(entity_types) if entity_types else "people, organizations, locations, dates, amounts"
            
            prompt = f"""Extract the following types of entities from the text: {entity_types_str}

Text:
{text[:8000]}

Return the entities as a JSON object with entity types as keys and lists of entities as values.
Example: {{"people": ["John Doe"], "organizations": ["ACME Corp"]}}

Entities:"""
            
            response = await self.llm.ainvoke([HumanMessage(content=prompt)])
            
            # Parse JSON response
            try:
                entities = json.loads(response.content)
            except json.JSONDecodeError:
                # Fallback: try to extract JSON from response
                import re
                json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
                if json_match:
                    entities = json.loads(json_match.group())
                else:
                    entities = {}
            
            logger.info(f"Extracted entities: {list(entities.keys())}")
            return entities
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}", exc_info=True)
            return {}

    async def answer_question(
        self,
        question: str,
        context: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Answer a question based on context.
        
        Args:
            question: Question to answer
            context: Context to use for answering
            conversation_history: Previous conversation messages
            
        Returns:
            Answer text
        """
        try:
            messages = []
            
            # System message
            messages.append(SystemMessage(content="""You are a helpful AI assistant that answers questions based on the provided context.
If you cannot answer the question based on the context, say so.
Be concise but thorough."""))
            
            # Add conversation history if provided
            if conversation_history:
                for msg in conversation_history[-5:]:  # Last 5 messages
                    if msg["role"] == "user":
                        messages.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        messages.append(AIMessage(content=msg["content"]))
            
            # Add current question with context
            messages.append(HumanMessage(content=f"""Context:
{context[:6000]}

Question: {question}

Answer:"""))
            
            response = await self.llm.ainvoke(messages)
            answer = response.content.strip()
            
            logger.info(f"Answered question with {len(answer)} characters")
            return answer
            
        except Exception as e:
            logger.error(f"Error answering question: {str(e)}", exc_info=True)
            return "I apologize, but I encountered an error while processing your question."

    async def generate_structured_output(
        self,
        text: str,
        output_schema: BaseModel,
        instructions: str
    ) -> BaseModel:
        """
        Generate structured output based on a Pydantic schema.
        
        Args:
            text: Input text
            output_schema: Pydantic model class for output
            instructions: Instructions for the LLM
            
        Returns:
            Parsed output matching the schema
        """
        try:
            parser = PydanticOutputParser(pydantic_object=output_schema)
            
            prompt = f"""{instructions}

{parser.get_format_instructions()}

Text:
{text[:8000]}

Output:"""
            
            response = await self.llm.ainvoke([HumanMessage(content=prompt)])
            result = parser.parse(response.content)
            
            logger.info(f"Generated structured output: {type(result).__name__}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating structured output: {str(e)}", exc_info=True)
            raise

    async def batch_classify_documents(
        self,
        documents: List[Dict[str, Any]],
        batch_size: int = 5
    ) -> List[DocumentClassificationOutput]:
        """
        Classify multiple documents in batches.
        
        Args:
            documents: List of document dictionaries with 'text' and optional 'metadata'
            batch_size: Number of documents to process in parallel
            
        Returns:
            List of classification results
        """
        import asyncio
        
        results = []
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            batch_results = await asyncio.gather(*[
                self.classify_document(doc.get("text", ""), doc.get("metadata"))
                for doc in batch
            ])
            results.extend(batch_results)
        
        logger.info(f"Batch classified {len(results)} documents")
        return results
