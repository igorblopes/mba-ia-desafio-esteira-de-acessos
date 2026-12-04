# Limitações e riscos

- A interpretação depende de uma chave Google AI Studio válida, do modelo configurado e da disponibilidade do serviço Gemini. O restante do fluxo não usa o modelo para escolher acessos ou aprovar recursos.
- A aplicação depende do diretório MCP e dos quatro serviços HTTP enquanto executa consultas ou efeitos. Falhas de escrita são tratadas com idempotência, retentativa e reconciliação; uma indisponibilidade prolongada além dos limites configurados pode terminar o pedido em falha para permitir reconciliação posterior.
- SQLite atende ao escopo de um avaliador sequencial e persiste estado entre reinícios do processo. Não fornece alta disponibilidade nem coordenação distribuída para múltiplas instâncias concorrentes.
- Autenticação da API, notificações reais, alteração de perfil e readmissão estão fora do escopo declarado.
- O enunciado não exige recuperação universal de reinício durante gravações externas; o reinício coberto pela solução é durante uma espera por resposta humana.
