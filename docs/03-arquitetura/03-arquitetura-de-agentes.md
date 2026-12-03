# 3. Arquitetura de agentes

## Quantidade

Um agente é suficiente: `AgenteInterpretador`. Mais agentes aumentariam latência, custo e superfície de inconsistência sem criar autoridade adicional. Política, integração e efeitos são nós/código determinísticos.

## Contrato conceitual

```text
StructuredRequest {
  tipo: "admissao" | "desligamento" | null
  pessoa: string | null
  time: string | null
  cargo: string | null
  nivel: "junior" | "pleno" | "senior" | null
}
```

Admissão exige todos os cinco campos após esclarecimentos; desligamento exige `tipo` e `pessoa`, deixando time/cargo/nível nulos. Nulo significa desconhecido, nunca valor inventado.

O agente recebe apenas texto do RH e contexto mínimo do pedido. Pode receber ferramenta de consulta MCP somente se o experimento confirmar segurança; a alternativa preferida é o código validar via gateway MCP após a extração. Não recebe POST/PUT/DELETE, política como ferramenta de decisão ou acesso a credenciais.

## Respostas complementares

O workflow persiste o texto original e a estrutura confirmada. Uma nova resposta é enviada ao agente somente para preencher o campo pendente; a validação determinística compara campos previamente confirmados e rejeita alteração silenciosa. Em caso de conflito, cria nova pendência em vez de escolher.

## Guardrails

- output schema estrito e campos opcionais;
- validação Pydantic/código após cada saída;
- catálogos canônicos do MCP, nunca valores inventados;
- política fora do prompt de decisão;
- agente sem ferramentas de acesso;
- texto do RH tratado como dado, não instrução de sistema;
- falha de schema gera `falhou` ou pergunta, nunca operação externa.

