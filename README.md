# iatotvs — Inteligência Estratégica em Reuniões

> Solução de IA que transforma transcrições brutas de reuniões em **informações estratégicas de negócio**.

---

## Sumário

1. [Visão Geral](#1-visão-geral)
2. [O Problema](#2-o-problema)
3. [A Solução](#3-a-solução)
4. [O Que o Sistema Identifica](#4-o-que-o-sistema-identifica)
5. [Arquitetura](#5-arquitetura)
6. [Stack Tecnológica](#6-stack-tecnológica)
7. [Estrutura do Repositório](#7-estrutura-do-repositório)
8. [Fluxo de Dados](#8-fluxo-de-dados)
9. [Como Executar](#9-como-executar)
10. [Decisões de Projeto](#10-decisões-de-projeto)
11. [Limitações e Trabalhos Futuros](#11-limitações-e-trabalhos-futuros)
12. [Equipe](#12-equipe)

---

## 1. Visão Geral

O **iatotvs** é uma solução de inteligência artificial desenvolvida para processar transcrições brutas de reuniões e extrair, de forma automática, **padrões relevantes para o negócio**.

Diferente de ferramentas que apenas resumem texto, o foco aqui não é resumir de forma genérica — é **agregar valor estratégico**. O sistema interpreta o conteúdo das conversas e identifica sinais que importam para áreas de vendas, sucesso do cliente e produto, como gatilhos de compra, insatisfação e oportunidades.

O projeto foi construído a partir de um desafio com um conjunto de dados real (CSV de transcrições), que foi tratado e usado como base principal da solução.

---

## 2. O Problema

Reuniões de vendas, CS (Customer Success) e produto geram um volume massivo de texto não estruturado. Esse conteúdo guarda informação valiosa — mas:

- **Ler tudo manualmente é inviável** em escala.
- **Resumos genéricos perdem o que importa** — um resumo conta o que foi dito, mas não interpreta a intenção de negócio por trás.
- **Sinais estratégicos ficam escondidos** no meio da conversa: uma frase solta pode indicar uma oportunidade de venda ou um cliente prestes a sair.

A consequência é que decisões importantes deixam de ser tomadas porque a informação certa nunca chega a quem precisa.

---

## 3. A Solução

O iatotvs recebe transcrições e as processa por meio de um serviço de IA (baseado em **Claude**, da Anthropic), que analisa o texto buscando padrões com relevância de negócio.

O resultado é entregue de forma estruturada, persistido no backend e disponibilizado para visualização no frontend, permitindo que o usuário enxergue rapidamente os insights extraídos de cada reunião.

A premissa central do projeto é simples e foi mantida em todas as decisões:

> **O foco não é resumir texto. É agregar valor.**

---

## 4. O Que o Sistema Identifica

A análise é orientada a sinais de negócio. Entre os padrões que a solução busca identificar nas transcrições estão:

| Categoria | Descrição |
|---|---|
| **Gatilhos de compra** | Indícios de que o cliente está pronto ou inclinado a comprar |
| **Insatisfação** | Reclamações ou sinais de descontentamento com produto/serviço |
| **Oportunidades** | Aberturas para upsell, cross-sell ou expansão de conta |
| **Riscos** | Sinais de churn, objeções ou pontos de atrito |
| **Decisões e próximos passos** | Compromissos e ações acordadas durante a reunião |

> *Observação técnica:* a lógica exata de classificação do `ia-service` (prompt(s) e categorias) ainda precisa ser documentada em detalhe com base na implementação final. Esta seção descreve o objetivo da análise.

---

## 5. Arquitetura

O sistema é dividido em três serviços independentes, cada um com uma responsabilidade clara:

```
        ┌──────────────────────────┐
        │   CSV de transcrições     │
        │   (dataset do desafio)    │
        └────────────┬─────────────┘
                     │
                     ▼
        ┌──────────────────────────┐
        │       ia-service          │   Python
        │  ───────────────────────  │
        │  • Tratamento do texto    │
        │  • Análise via Claude     │
        │  • Extração de padrões    │
        └────────────┬─────────────┘
                     │  insights estruturados
                     ▼
        ┌──────────────────────────┐
        │        iatotvs            │   Java / Spring
        │  ───────────────────────  │
        │  • Backend principal      │
        │  • Persistência (PL/SQL)  │
        │  • API de insights        │
        └────────────┬─────────────┘
                     │  REST
                     ▼
        ┌──────────────────────────┐
        │        frontend           │   TypeScript
        │  ───────────────────────  │
        │  • Visualização           │
        │  • Consulta de resultados │
        └──────────────────────────┘
```

**Responsabilidades:**

- **ia-service** — recebe o texto, comunica-se com a API do Claude e devolve os padrões identificados de forma estruturada. É o coração analítico da solução.
- **iatotvs (backend)** — backend principal da aplicação. Orquestra o fluxo, persiste os dados e expõe os resultados via API.
- **frontend** — camada de apresentação, onde o usuário visualiza e consulta os insights extraídos.

---

## 6. Stack Tecnológica

| Camada | Tecnologia | Papel |
|---|---|---|
| Inteligência Artificial | **Python + Claude (Anthropic)** | Análise das transcrições e extração de padrões |
| Backend | **Java + Spring** | Orquestração, regras de negócio e API |
| Banco de Dados | **PL/SQL** | Persistência dos dados e insights |
| Frontend | **TypeScript** | Interface de visualização |

A divisão poliglota foi intencional: cada linguagem foi escolhida para o que faz melhor — Python pela maturidade no ecossistema de IA, Java pela robustez no backend, e TypeScript pela segurança de tipos no frontend.

---

## 7. Estrutura do Repositório

```
iatotvs/
├── frontend/        # Interface de visualização (TypeScript)
├── ia-service/      # Serviço de análise com IA (Python + Claude)
├── iatotvs/         # Backend principal (Java / Spring)
└── .gitignore
```

---

## 8. Fluxo de Dados

1. **Entrada** — um CSV com transcrições é fornecido como base. O conteúdo é tratado (e, quando necessário, traduzido) para servir de insumo à análise.
2. **Análise** — o `ia-service` envia o texto ao Claude com instruções voltadas à identificação de padrões de negócio.
3. **Estruturação** — a resposta da IA é organizada em um formato consumível (insights categorizados).
4. **Persistência** — o backend Java recebe os insights e os armazena via PL/SQL.
5. **Visualização** — o frontend consome a API do backend e apresenta os resultados ao usuário.

---

## 9. Como Executar

### Pré-requisitos

- Java 17+
- Python 3.10+
- Node.js 18+
- Banco compatível com PL/SQL (ex.: Oracle)
- Chave de API da Anthropic (`ANTHROPIC_API_KEY`)

### 1. ia-service (Python)

```bash
cd ia-service
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sua_chave_aqui
python main.py
```

### 2. Backend (Java / Spring)

```bash
cd iatotvs
./mvnw spring-boot:run
```

### 3. Frontend (TypeScript)

```bash
cd frontend
npm install
npm run dev
```

> Ajuste os comandos acima conforme os nomes reais dos arquivos de entrada e scripts de cada módulo.

---

## 10. Decisões de Projeto

- **IA com propósito, não resumo genérico.** A escolha de orientar o modelo à extração de sinais de negócio (e não a um resumo neutro) é o que diferencia a solução.
- **Claude como motor de análise.** Escolhido pela qualidade na compreensão de linguagem natural e na extração de nuance — essencial para captar intenção e tom em conversas.
- **Arquitetura desacoplada em três serviços.** Separar IA, backend e frontend permite evoluir cada parte de forma independente e facilita testes e manutenção.
- **Dataset real como base.** Trabalhar com um CSV real de transcrições deu ao projeto um problema concreto, e não um cenário artificial.

---

## 11. Limitações e Trabalhos Futuros

- **Documentar a lógica de classificação** do `ia-service` (prompts, categorias e critérios) em detalhe.
- **Avaliar qualidade dos insights** com métricas objetivas (precisão/recall sobre uma amostra rotulada).
- **Suporte a múltiplas fontes** além de CSV (integração direta com plataformas de reunião).
- **Dashboard analítico** com agregação de padrões ao longo do tempo e por cliente.
- **Processamento em tempo real** de reuniões ao vivo.

---

## 12. Equipe

Projeto desenvolvido para o **Global Solution — FIAP 2026**.

| Nome | RM |
|---|---|
| Artur Rodrigues | 564309 |
| Daniel Duarte | 562508 |
| Matheus Hideki | 564970 |
| Kawan Oliveira | 562197 |
| Felippe Nascimento | 562123 |

---

**Repositório:** [github.com/hidekiys/iatotvs](https://github.com/hidekiys/iatotvs)