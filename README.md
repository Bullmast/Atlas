# atlas

## Setup

O ambiente é gerido por conda. O `environment.yml` instala o Python e, via pip,
o próprio projeto em modo editable (`-e .[dev]`), pelo que todas as dependências
vêm do `pyproject.toml` (fonte única).

```bash
# criar o ambiente (instala deps + projeto editable automaticamente)
conda env create -f environment.yml
conda activate atlas

# atualizar um ambiente já existente
conda env update -f environment.yml --prune
```

## Notebooks

Abrir os notebooks em `notebooks/` com o kernel **atlas** (Python 3.12):

- **VS Code:** selecionar o kernel `atlas` no canto superior direito do notebook.
  O `.vscode/settings.json` fixa o working directory na raiz do projeto, por isso
  caminhos relativos como `data/raw` resolvem corretamente.
- **Jupyter Lab:** `jupyter lab` (arrancar a partir da raiz do projeto).

O editable install permite `from src.ingest import load_folder` a partir de
qualquer diretório, sem manipular o `sys.path`.
