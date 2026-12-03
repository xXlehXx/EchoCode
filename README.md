<div align="center">

# EchoCode v2

**Tutor de programação acessível por áudio, alto contraste e navegação 100% via teclado físico**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-1E3A8A?style=for-the-badge)](https://github.com/TomSchimansky/CustomTkinter)
[![Google Gemini](https://img.shields.io/badge/IA-Google%20Gemini-FACC15?style=for-the-badge&logo=googlegemini&logoColor=black)](https://ai.google.dev/)
[![UnB](https://img.shields.io/badge/UnB-Licenciatura%20em%20Computa%C3%A7%C3%A3o-003366?style=for-the-badge)](https://unb.br/)

</div>

---

## Sobre o Projeto

O **EchoCode** é um tutor interativo de programação desenvolvido na **Universidade de Brasília (UnB)**, no curso de **Licenciatura em Computação**. Projetado sob os princípios do **Design Universal**, o sistema elimina barreiras visuais e sintáticas no ensino introdutório de programação, atendendo estudantes com **deficiência visual** (cegueira total ou baixa visão) e iniciantes em lógica computacional.

---

## Visão do Produto

* **PARA** estudantes de programação (com foco em pessoas com deficiência visual — cegueira ou baixa visão — e iniciantes em lógica computacional) que querem aprender fundamentos de algoritmos e Python com autonomia;
* **QUE** enfrentam ambientes visuais densos, leitores de tela que leem símbolos de código de forma confusa e materiais estáticos que não respondem às suas dúvidas;
* **O EchoCode** é um tutor de programação áudio-nativo e de alto contraste;
* **QUE** combina síntese de voz dedicada, navegação 100% pelo teclado físico e Inteligência Artificial (**Google Gemini**) para gerar micro-aulas dinâmicas, questões de aquecimento e desafios de raciocínio lógico com avaliação socrática;
* **AO CONTRÁRIO** de buscadores tradicionais, chats genéricos ou IDEs pesadas que despejam blocos longos de código e exigem mouse;
* **O NOSSO SOFTWARE** entrega um fluxo curto, limpo e previsível, focado em raciocínio lógico, áudio natural e atalhos diretos.

---

## Funcionalidades & Metodologia (3 Etapas)

1. **Explicação Conceitual por Áudio:** Resumo objetivo em até **3 frases curtas**, escrito sem símbolos que atrapalhem a leitura em voz alta.
2. **Aquecimento com 2 Questões:** Múltipla escolha com atalhos diretos no teclado (`A–D` ou `1–4`), dicas socráticas e feedback imediato.
3. **Desafio de Raciocínio Lógico:** Pergunta conceitual respondida com apenas **1 ou 2 palavras** (evitando o atrito de digitar sintaxe complexa) e avaliada pela IA.

### Diferenciais Técnicos
* **Fila de Voz Assíncrona (`queue.Queue` + `pyttsx3`):** Executa em *thread* separada para não travar a janela e evitar sobreposição de falas, com ajuste fonético em tempo real (`EchoCode` → `Ecocoude`).
* **Interface de Alto Contraste (`CustomTkinter`):** Visual escuro arredondado com tipografia ampliada e contraste marcante para facilitar a leitura.
* **Contratos Estruturados com Pydantic & Fallback:** O `core_ia.py` valida a saída JSON da IA e alterna automaticamente entre `gemini-3.5-flash-lite` e `gemini-3.8-flash` em caso de instabilidade.

---

## Atalhos de Teclado

| Tecla / Atalho | O que faz |
| :--- | :--- |
| **`Enter`** | Inicia a aula, avança da explicação ou envia a resposta do desafio |
| **`A`, `B`, `C`, `D`** ou **`1`, `2`, `3`, `4`** | Escolhe a alternativa diretamente nas questões |
| **`Ctrl + R`** | Repete a última fala do tutor |
| **`Ctrl + H`** | Exibe e lê em voz alta uma dica para a etapa atual |

---

## Estrutura do Repositório

```text
EchoCode/
├── app_gui.py        # Interface CustomTkinter, atalhos e fila de voz
├── core_ia.py        # Integração com Gemini, esquemas Pydantic e fallback
├── .env              # Chave GEMINI_API_KEY local (não vai para o GitHub)
├── .gitignore        # Arquivos ignorados pelo Git
└── README.md         # Documentação do projeto
