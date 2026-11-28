# Plano: NotificationsAPI serverless (Azure Functions + Bicep)

> Somente plano; nada é provisionado. Requisitos exatos da Fase 3 a confirmar no enunciado (PDF ainda não recebido).

## Situação atual
`fcg-notifications-api` é um host ASP.NET Core com MassTransit/RabbitMQ:
- `IdentityConsumer<T>` mantém projeção de identidades;
- `PaymentNotificationConsumer` consome `PaymentProcessedEvent`;
- `NotificationDispatcher`/`NotificationWorker` entregam por `INotificationSink` (hoje `ConsoleNotificationSink`, com `SensitiveDataMasker`);
- persistência em PostgreSQL (EF Core) com outbox/intents e comandos de recuperação.

## Arquitetura-alvo
```
Payments/Users --(evento)--> Azure Service Bus (tópico/fila) --> Azure Function (isolated worker, .NET) --> sink de entrega (e-mail/log)
                                                                          |--> Postgres (Flexible Server) ou Table Storage
```
- Trigger `ServiceBusTrigger` no lugar dos consumers MassTransit. O RabbitMQ continua para o resto do sistema; a ponte RabbitMQ → Service Bus é a decisão aberta mais importante (ver riscos).
- Reaproveitar sem mudar: `NotificationDispatcher`, `INotificationSink`, `SensitiveDataMasker`, contratos de `Contracts/Purchase|Identity`. Extrair para uma lib `FCG.Notifications.Core` para a Function e o host atual compartilharem.
- Idempotência: manter a chave de intent já existente (evento reentregue não duplica notificação).
- Observabilidade: correlation id lido de `application properties` da mensagem (`traceparent`/`X-Correlation-Id`) e colocado no escopo de log, como no middleware dos serviços.

## IaC com Bicep (`infra/notifications/`)
Módulos, todos com parâmetros e sem segredos no repo:
| Módulo | Recursos |
|---|---|
| `storage.bicep` | Storage Account (requisito da Function) |
| `servicebus.bicep` | Namespace, tópico `payments`, subscription `notifications` + DLQ |
| `monitor.bicep` | Log Analytics + Application Insights |
| `function.bicep` | Plano Consumption (Y1/Flex), Function App com identidade gerenciada, app settings (sem chave: acesso a Service Bus por RBAC `Azure Service Bus Data Receiver`) |
| `main.bicep` | compõe os módulos, `param environment`, `param location` |
Segredos (string de conexão do banco) via Key Vault reference; valores nunca no `.bicepparam` versionado.

## Etapas
1. Extrair `FCG.Notifications.Core` e manter os testes atuais verdes.
2. Projeto `FCG.Notifications.Functions` (isolated worker) com `ServiceBusTrigger` chamando o dispatcher; testes unitários da função com mensagens fake.
3. Bicep dos módulos acima; `az bicep build` + `az deployment group what-if` no CI (sem `create`).
4. Workflow de deploy **manual** com aprovação (fora do escopo desta rodada; deploy só com o Gabriel).
5. Documentar limites: cold start, concorrência (`maxConcurrentCalls`), retry/DLQ.

## Riscos e perguntas abertas
- Ponte de eventos RabbitMQ → Service Bus (MassTransit com transporte Azure Service Bus nos publicadores, ou um bridge) — decidir.
- Banco: Postgres exige rede/firewall; alternativa serverless com Table Storage muda o modelo de outbox.
- Custo/crédito Azure da conta FIAP; usar Consumption e `what-if` por padrão.
- O enunciado pode pedir Azure Functions com HTTP trigger em vez de fila: reavaliar.
