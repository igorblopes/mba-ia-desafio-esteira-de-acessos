# Validação prática

O script experimentos/dominio/validar_dominio.py executa 16 cenários: admissão, incompletude, pendência, aprovação ou recusa, consumo repetido, tentativas, ambiguidade, identidade, desligamento, transição inválida, roundtrip, contrato público e conclusão prematura.

Execução:

    $env:PYTHONPATH='src'
    uv run python experimentos/dominio/validar_dominio.py

Resultado observado: VALIDADO, 16 cenários, roundtrip preservado. Isso comprova regras locais em memória, não garantia distribuída, execução externa ou persistência.
