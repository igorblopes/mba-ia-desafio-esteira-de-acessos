# Riscos e limitações

- A ausência de `GOOGLE_API_KEY` no processo impede validar Gemini real.
- A ausência do executor padrão impede a homologação HTTP dos cenários prioritários.
- A prova cross-process usa workflow controlado, não o grafo principal completo.
- Consumo atômico, replay e barreiras foram implementados/revisados, mas não substituem a evidência de execução oficial.
- A Garantia 2 não deve ser declarada concluída.

Próximo escopo: Passo 25, somente após fechar os bloqueios necessários para a validação integrada.
