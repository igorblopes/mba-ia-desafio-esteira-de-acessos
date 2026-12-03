# Diagramas

## Modelo

    pedidos 1--0..1 pedido_sessoes
    pedidos 1--N pendencias 1--0..1 respostas_humanas
    pedidos 1--1 planos
    pedidos 1--N operacoes 1--N tentativas
    operacoes 1--0..1 resultados_operacoes
    pedidos 1--N auditoria

## Fontes de verdade

    Pedido/pendência/operação/auditoria -> SQLite da aplicação
    Eventos e estado de execução -> SqliteSessionService ADK
    Existência efetiva do acesso -> sistemas externos Nimbus

## Consumo de pendência

    resposta -> BEGIN IMMEDIATE -> verificar ativa
       -> inserir resposta UNIQUE -> marcar consumida -> COMMIT
       -> segunda resposta: sem pendência ativa -> rejeitar

## Recuperação

    reinício -> abrir mesmo arquivo -> pedido + pendência + sessão
             -> nova instância ADK -> recuperar estado -> retomar futuro workflow

## Fronteiras transacionais

    transação SQLite: dados relacionados da aplicação
    chamada externa: fora da transação
    ADK session service: transação própria, sem atomicidade compartilhada
