# Arquitetura

O plano oficial separa `nao_sensiveis` e `sensiveis`. Os primeiros seguem pelos
ramos existentes; os segundos geram uma única solicitação ao gestor do time.
Após a resposta, o chamador fornece a `DecisaoGestor` persistida aos mesmos nós
determinísticos e ao mesmo executor resiliente.
