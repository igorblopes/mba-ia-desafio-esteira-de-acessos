# Normalização e mapeamento

A normalização de nomes e acentos é responsabilidade do servidor MCP. O cliente preserva os identificadores e valores canônicos recebidos; não mantém cópia local do diretório.

Resposta MCP vira modelo de domínio somente após validação estrutural. Valor inexistente é ResultadoConsulta.INEXISTENTE; falha técnica não é convertida em ausência.
