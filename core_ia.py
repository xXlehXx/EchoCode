import os
import json
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Carrega a chave GEMINI_API_KEY do arquivo .env
load_dotenv()

# --- 1. MODELOS DE DADOS (PYDANTIC) ---

class Questao(BaseModel):
    pergunta: str = Field(description="Enunciado claro e direto da questão, sem depender de imagens.")
    alternativas: List[str] = Field(description="Lista com exatamente 4 strings, começando com 'a) ', 'b) ', 'c) ', 'd) '.")
    resposta_certa: str = Field(description="Apenas a letra minúscula da alternativa correta: 'a', 'b', 'c' ou 'd'.")
    dica: str = Field(description="Dica pedagógica socrática que ajuda o aluno a pensar sem entregar a resposta.")

class DesafioPratico(BaseModel):
    enunciado: str = Field(description="Pergunta objetiva de raciocínio lógico ou arquitetura que possa ser respondida com apenas 1 ou 2 palavras (sem precisar escrever código ou símbolos).")
    dica: str = Field(description="Dica pedagógica socrática que ajuda o aluno a lembrar do conceito ou estrutura lógica.")
    exemplo_solucao: str = Field(description="Resposta esperada em 1 ou 2 palavras.")

class AulaEchoCode(BaseModel):
    tema: str = Field(description="Nome do tema estudado.")
    explicacao: str = Field(description="Explicação clara, objetiva e acessível em até 3 frases curtas.")
    questoes: List[Questao] = Field(description="Exatamente 2 questões de múltipla escolha para aquecimento.")
    desafio: DesafioPratico = Field(description="1 desafio prático de escrita de código.")

class AvaliacaoCodigo(BaseModel):
    acertou: bool = Field(description="True se o código do aluno resolve o desafio corretamente, False caso contrário.")
    feedback_voz: str = Field(description="Explicação curta (máx 3 frases), encorajadora e fácil de ouvir em voz alta sobre o acerto ou o que precisa ser corrigido.")

# --- 2. FUNÇÕES DE COMUNICAÇÃO COM O GEMINI ---

def _obter_cliente():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Chave GEMINI_API_KEY não encontrada no arquivo .env.")
    return genai.Client(api_key=api_key)

def _chamar_gemini_estruturado(prompt: str, schema_pydantic):
    """Tenta gerar resposta usando o modelo mais rápido com fallback automático."""
    client = _obter_cliente()
    modelos = ['gemini-3.5-flash-lite', 'gemini-3.8-flash']

    for modelo in modelos:
        try:
            if 'lite' in modelo:
                config = types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=schema_pydantic,
                    temperature=0.6,
                )
            else:
                config = types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=schema_pydantic,
                    temperature=0.6,
                    thinking_config=types.ThinkingConfig(thinking_budget=0)
                )

            response = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=config,
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"[AVISO core_ia] Falha no modelo {modelo}: {e}")
            continue

    return None

def gerar_aula_completa(tema: str):
    """Gera explicação + 2 questões de múltipla escolha + 1 desafio de raciocínio lógico (1-2 palavras)."""
    prompt = f"""
    Você é o EchoCode, um tutor de programação acessível, inclusivo e socrático.
    Crie uma micro-aula sobre '{tema}' em Python focada em lógica de programação.
    Regras importantes:
    - O conteúdo será lido em voz alta por um sintetizador de voz. Evite símbolos visuais e explique de forma clara e natural.
    - 'explicacao': máximo 3 frases diretas, dando a base necessária para resolver os exercícios.
    - 'questoes': exatamente 2 perguntas de múltipla escolha (a, b, c, d).
    - 'desafio': faça uma pergunta curta de raciocínio lógico sobre o tema que o aluno consiga responder digitando apenas UMA ou DUAS palavras (ex: 'booleano', 'return', 'lista', 'while', 'índice zero'). NUNCA peça para escrever linhas de código com parênteses, dois pontos ou indentação.
    """
    return _chamar_gemini_estruturado(prompt, AulaEchoCode)

def avaliar_codigo_aluno(tema: str, enunciado_desafio: str, resposta_aluno: str):
    """Avalia a resposta curta (1-2 palavras) do aluno e retorna feedback socrático para áudio."""
    prompt = f"""
    Você é o EchoCode, um tutor de programação acessível.
    Tema da aula: {tema}
    Pergunta lógica feita ao aluno: {enunciado_desafio}
    Resposta digitada pelo aluno: "{resposta_aluno}"

    Avalie se o aluno acertou o conceito lógico pedido (aceite sinônimos corretos em português ou inglês, como 'loop' ou 'laço', 'booleano' ou 'bool', sem se importar com maiúsculas ou acentos).
    Escreva 'feedback_voz' em português claro, sem símbolos estranhos que atrapalhem a leitura em voz alta. Máximo de 3 frases.
    """
    return _chamar_gemini_estruturado(prompt, AvaliacaoCodigo)