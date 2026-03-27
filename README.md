# Extrator de Planilha Pediatria

Ferramenta em Python para consolidar dados de quatro abas de uma planilha Excel hospitalar em uma lista única.

## Objetivo

Extrair das abas de interesse:

- Diarismo
- Utin A
- Utin B
- Sala de Parto

E gerar uma saída consolidada com as colunas:

- Nome do Profissional
- Pasta de Trabalho
- Data do Evento
- Valor Liquido

## Regras aplicadas na consolidação

- Só entram registros com **valor maior que zero**
- Linhas de total são ignoradas
- Nomes quebrados em duas linhas são unidos
- Sufixos numéricos no fim do nome, como `- 833`, são removidos
- Na aba **Sala de Parto**, a coluna **COMPLEM.** é usada como **Valor Liquido**

## Arquivos do projeto

- `extrair_pediatria.py`: extrator principal e uso por linha de comando
- `extrair_pediatria_gui.py`: interface gráfica simples em Tkinter
- `requirements.txt`: dependências do projeto
- `extrair_pediatria.conf`: arquivo criado automaticamente na primeira execução para guardar preferências

## Estrutura sugerida

```text
meu_projeto/
├─ extrair_pediatria.py
├─ extrair_pediatria_gui.py
├─ PEDIATRAS_Ref_01.2026.xls
├─ requirements.txt
├─ README.md
├─ .gitignore
├─ extrair_pediatria.conf
├─ output/
└─ .venv/
```

## Requisitos

- Python 3.10+ recomendado
- pip
- Tkinter disponível no Python instalado

## Ambiente virtual

### Windows (Prompt de Comando)

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Windows (PowerShell)

Se houver bloqueio de execução:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

Depois ative:

```powershell
.venv\Scripts\Activate.ps1
```

## Instalação das dependências

```bash
pip install -r requirements.txt
```

## requirements.txt

```txt
pandas
openpyxl
xlrd
```

## Como usar pela interface

Execute:

```bash
python extrair_pediatria_gui.py
```

Na primeira execução, o programa:

- cria `extrair_pediatria.conf`
- usa `output` como pasta padrão de saída
- salva sua preferência de formato de data

### Opções da interface

- Selecionar a planilha Excel `.xls` ou `.xlsx`
- Escolher a pasta de saída
- Selecionar o formato da data:
  - `AAAA-MM-DD`
  - `DD/MM/AAAA`

## Como usar pela linha de comando

### Exemplo básico

```bash
python extrair_pediatria.py PEDIATRAS_Ref_01.2026.xls
```

Isso gera os arquivos na pasta `output`, usando as preferências salvas no `extrair_pediatria.conf`.

### Definindo formato da data e salvando preferência

```bash
python extrair_pediatria.py PEDIATRAS_Ref_01.2026.xls --date-format br --save-config
```

### Definindo outra pasta de saída

```bash
python extrair_pediatria.py PEDIATRAS_Ref_01.2026.xls --output-dir resultados --save-config
```

### Definindo prefixo dos arquivos

```bash
python extrair_pediatria.py PEDIATRAS_Ref_01.2026.xls --prefix janeiro_2026
```

## Problemas comuns

### `ModuleNotFoundError`

Instale as dependências:

```bash
pip install -r requirements.txt
```

### Erro ao ler arquivo `.xls`

Verifique se `xlrd` está instalado:

```bash
pip install xlrd
```

### `python` não é reconhecido

Teste:

```bash
py --version
```

Ou reinstale o Python marcando a opção para adicionar ao PATH.

### Tkinter não abre

No Windows, normalmente ele já vem com o Python oficial. Se não abrir, reinstale o Python oficial do site do Python.

## Git

```bash
git init
git add .
git commit -m "Projeto inicial do extrator"
```
