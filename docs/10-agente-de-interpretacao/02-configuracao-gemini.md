# Configuração Gemini

ADK fixado: 2.2.0. Modelo configurável por GEMINI_MODEL, com padrão documentado gemini-3.8-flash. Parâmetros: temperatura 0.0, máximo de 256 tokens e timeout de 30 segundos.

GOOGLE_API_KEY é lida somente do ambiente; não é registrada. GOOGLE_GENAI_USE_VERTEXAI permite a configuração alternativa prevista pelo SDK. Sem credencial, o serviço falha antes de iniciar chamada externa.
