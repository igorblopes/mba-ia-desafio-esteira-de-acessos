# Suspensão e retomada

Eventos de suspensão guardam interrupt, sessão e invocação. A retomada registra
o mesmo interrupt antes de enviar `FunctionResponse`. O checkpoint durável e a
pendência continuam sendo fontes separadas de execução e negócio.
