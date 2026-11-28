# Exercícios resolvidos da Fase 3 aplicados ao FCG

Complementa `plano-estudos-fase-3.md` (blocos 2, 9 e 7). Soluções em rascunho, não compiladas nem executadas;
nenhum segredo e nenhum deploy. Os temas seguem a lista informal da Fase 3, ainda não confirmada pelo enunciado.

## Exercício 1 (bloco 2/3): rotas do gateway YARP

Objetivo: expor Users e Catalog por um único host, mantendo o JWT validado no Catalog.

```json
{
  "ReverseProxy": {
    "Routes": {
      "users":   { "ClusterId": "users",   "Match": { "Path": "/users/{**rest}" },
                   "Transforms": [ { "PathRemovePrefix": "/users" } ] },
      "catalog": { "ClusterId": "catalog", "Match": { "Path": "/catalog/{**rest}" },
                   "Transforms": [ { "PathRemovePrefix": "/catalog" } ] }
    },
    "Clusters": {
      "users":   { "Destinations": { "d1": { "Address": "http://users:8080/" } } },
      "catalog": { "Destinations": { "d1": { "Address": "http://catalog:8080/" } } }
    }
  }
}
```

Os nomes `users` e `catalog` são os serviços do Compose. Payments e Notifications ficam fora (só health).
Verificação: `curl -i http://localhost:<porta>/catalog/health/ready` deve devolver 200; sem token,
rota autenticada do Catalog devolve 401 (o gateway só repassa o header `Authorization`).

## Exercício 2 (bloco 9): correlation id e traceparent

Regra: se a requisição traz `traceparent` (W3C: `00-<traceId 32 hex>-<spanId 16 hex>-<flags>`), o `TraceId` do log
é o mesmo; senão, gera-se um novo. O `CorrelationId` vem de `X-Correlation-Id` ou é gerado e devolvido na resposta.
É o que os PRs #3 de observabilidade fazem nos 4 serviços. Para o gateway, repetir o middleware e encaminhar os
dois headers. Exemplo de linha de log esperada:

```json
{"level":"Information","message":"GET /health/ready 200","CorrelationId":"b1f0...","TraceId":"4bf92f3577b34da6a3ce929d0e0e4736","SpanId":"00f067aa0ba902b7"}
```

Teste: enviar `traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01` ao Catalog e conferir o
`TraceId` no log (`docker compose logs catalog`).

## Exercício 3 (bloco 7): Bicep da Function de Notifications

```bicep
param location string = resourceGroup().location
param namePrefix string = 'fcgnotif'

resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: '${namePrefix}${uniqueString(resourceGroup().id)}'
  location: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
}

resource ai 'Microsoft.Insights/components@2020-02-02' = {
  name: '${namePrefix}-ai'
  location: location
  kind: 'web'
  properties: { Application_Type: 'web' }
}

resource plan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: '${namePrefix}-plan'
  location: location
  sku: { name: 'Y1', tier: 'Dynamic' }
}

resource fn 'Microsoft.Web/sites@2023-12-01' = {
  name: '${namePrefix}-func'
  location: location
  kind: 'functionapp'
  properties: {
    serverFarmId: plan.id
    siteConfig: {
      appSettings: [
        { name: 'FUNCTIONS_WORKER_RUNTIME', value: 'dotnet-isolated' }
        { name: 'FUNCTIONS_EXTENSION_VERSION', value: '~4' }
        { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: ai.properties.ConnectionString }
      ]
    }
  }
}
```

Faltam de propósito: `AzureWebJobsStorage` e a conexão do Service Bus, que dependem de secret/identidade
gerenciada e só entram com OK do Gabriel. Validação sem aplicar: `az bicep build --file main.bicep` e
`az deployment group what-if`, em ambiente de teste.
