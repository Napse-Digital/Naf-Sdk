# `knowledge-management` — Agente de Gestão do Conhecimento

**Primeiro agente específico do NOF** — dogfooding interno da Napse. Construído na **F8**.

## Pré-requisito (bloqueante)

⚠️ As responsabilidades deste agente **só serão fechadas após a leitura completa**:

1. Da página Notion **"Arquitetura da Empresa"** (já existe, com nomenclatura legada a reconciliar via `/state-sync`).
2. Da página Notion **"NOF (Napse Operation Framework)"** (atualmente **vazia** — deve ser materializada antes de F8 começar).

Antes desses dois pré-requisitos, não há especificação válida para este agente.

## Esboço inicial (placeholder)

- Recupera, sintetiza e mantém a base de conhecimento da empresa em memória persistente sobre o NAF SDK.
- Detecta divergência entre fontes (Notion ↔ Linear ↔ código) e dispara `/state-sync` com evento de auditoria.
- Opera como **System Memory** writer + reader.

## Status

🚧 Não iniciado. Bloqueado por NOF vazio no Notion.

## Eval obrigatório

Contrato inicial: `.napse/evals/agents/knowledge-management.yaml`.

O agente não pode ser ativado enquanto o manifesto estiver `blocked`, sem casos,
baseline e resultado PASS.
