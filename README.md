# RCEH — Revista Cearense de Estudos Históricos

Projeto em Quarto para publicação do site oficial da **RCEH** no GitHub Pages (`https://walterfr.com.br/RCEH/`).

## Como publicar no GitHub
1. Extraia os arquivos deste pacote na raiz do repositório `https://github.com/walterfr/RCEH`.
2. Em `submissoes.qmd`, substitua `[INSERIR_LINK_DO_FORMULARIO_1]` e `[INSERIR_LINK_DO_FORMULARIO_3]` pelos links públicos dos Formulários 1 e 3.
3. Em `expediente.qmd`, adicione os nomes do Conselho Editorial antes de solicitar o ISSN ao CBISSN/IBICT.
4. No GitHub, acesse **Settings > Pages**, selecione **Deploy from a branch** e escolha a branch `gh-pages` (pasta `/(root)`).
5. A cada `git push` na branch `main`, o GitHub Actions renderiza e atualiza o site automaticamente.

## Caixa "Como citar"
A caixa com os formatos de citação e os arquivos RIS e BibTeX é gerada por `_citacao/citacao.lua` em toda página que tenha `citation` com `container-title` no cabeçalho. Não escreva a citação à mão. Use `edicoes/v1-2026/editorial-v1-2026.qmd` como modelo e preencha:

- `author`, com `given` e `family` separados para cada pessoa;
- `title` (e `subtitle`, se houver), `date` no formato AAAA-MM-DD, `keywords` e `abstract`;
- em `citation`: `container-title`, `volume`, `doi`, `url` e, quando houver, `issue`, `page` (ex.: `10-28`), `issn` e `pdf-url`.

O mesmo arquivo põe no cabeçalho da página as etiquetas `citation_*` que o Google Acadêmico lê. A do PDF só entra quando `pdf-url` aponta para um arquivo na mesma pasta da página, como o [Google exige](https://scholar.google.com/intl/en/scholar/inclusion.html).

## Apoie o projeto

Se este projeto te ajudou, considere apoiar o desenvolvimento — qualquer contribuição ajuda a manter e melhorar o projeto:

- ❤️ [GitHub Sponsors](https://github.com/sponsors/walterfr)
- ☕ [Ko-fi](https://ko-fi.com/walterfr)
- ☕ [Buy Me a Coffee](https://buymeacoffee.com/walterfr)

### Pix (Brasil)

Escaneie o QR code no app do seu banco, ou use a chave **copia e cola** abaixo:

<img src="https://raw.githubusercontent.com/walterfr/UltraStarKaraokeMaker/main/docs/pix-qr.png" alt="QR Code Pix" width="200" />

```
00020101021126400014br.gov.bcb.pix0118walterfr@gmail.com5204000053039865802BR5915WALTER REBOUCAS6009FORTALEZA62070503***63045603
```
