from typing import Optional
from app.domain.interfaces.llm_provider import ILLMProvider
from app.core.config import settings


class LLMProviderFactory:
    """Factory para crear proveedores de LLM"""
    
    @staticmethod
    def create_provider(provider_type: Optional[str] = None) -> ILLMProvider:
        """
        Crea un proveedor de LLM según el tipo especificado.
        Si no se especifica, usa el configurado en settings.
        """
        provider = provider_type or settings.LLM_PROVIDER
        
        if provider == "gemini":
            from app.infrastructure.llm.gemini_provider import GeminiLLMProvider
            return GeminiLLMProvider()
        else:
            raise ValueError(f"Proveedor de LLM no soportado: {provider}")

