# Estabilização da espera

O adaptador só retorna depois que o `run_async` termina. Se o stream terminar
com `long_running_tool_ids`, a execução é marcada como suspensa e a pendência
fica correlacionada. Não há sleep, polling ou conexão HTTP mantida durante a
espera humana.
