# English Tutor

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · **Português (BR)** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Um tutor pessoal de inglês que funciona dentro de um agente de IA ([Claude Code](https://claude.com/claude-code), Codex e outros). O agente dá aulas, passa exercícios em arquivos, corrige suas respostas, acompanha seus erros e lembra você de revisar.

## Primeiros passos

1. Instale um destes agentes e faça login nele: [Claude Code](https://claude.com/claude-code), [Codex](https://developers.openai.com/codex), [Antigravity](https://antigravity.google), [Cursor / Grok](https://cursor.com/cli) ou [Gemini CLI](https://geminicli.com).
2. Peça a ele: "Instale o Python 3, se ainda não estiver instalado".
3. Clone o repositório.
4. Abra a pasta do projeto no Finder (macOS) ou no Explorador de Arquivos (Windows) e dê um clique duplo em `English.app` (macOS) ou `English.bat` (Windows). A página abre no navegador.
5. Clique em **Get started** e responda a algumas perguntas. Depois disso, o tutor vai propor criar sua primeira aula.
6. Você também pode iniciar o tutor no aplicativo do agente que já costuma usar. Abra o aplicativo, conecte a pasta do projeto e escreva "Vamos começar".
7. Você também pode trabalhar com o tutor em um editor de código, como o VS Code, se ele permitir conversar com agentes. Instale o editor e a extensão do seu agente, abra a pasta do projeto e escreva "Vamos começar" no chat.

Depois de reiniciar o computador, dê um clique duplo em `English.app` ou `English.bat` de novo. Se tiver vários agentes, escolha um na parte de cima do chat.

**No terminal, sem a página:**

1. Abra um terminal na pasta do projeto.
   - macOS: clique com o botão direito na pasta no Finder e escolha **Serviços** → **Novo Terminal na Pasta**.
   - Windows: clique com o botão direito na pasta no Explorador de Arquivos e escolha **Abrir no Terminal**.
2. Digite o comando do seu agente e pressione Enter: `claude`, `codex`, `agy` (Antigravity), `grok` ou `cursor-agent` (Cursor / Grok), `gemini`. Se o comando não for encontrado, instale a versão do agente para o terminal.
3. Escreva "Vamos começar". O agente fará algumas perguntas (idioma, nível, objetivos, profissão) e criará sua pasta `users/<nome>/` a partir dos modelos.
4. Comece a estudar. Há exemplos de pedidos em [`prompts/en.md`](prompts/en.md) e, depois da configuração, no seu idioma em `prompts/<código>.md`.

Se não houver pasta de aluno, o agente vai propor a configuração no seu primeiro pedido.

**Manualmente, sem o agente:** crie uma pasta `users/<nome>/`, copie `templates/profile.md` para ela e preencha os campos no lugar dos comentários `<!-- … -->`. O agente cria os outros arquivos na primeira sessão.

```bash
mkdir -p users/ana && cp templates/profile.md users/ana/
```

## Como funciona

1. Você escreve para o agente: "quero aprender frases para entrevistas de emprego", "corrija: …", "vamos revisar as palavras antigas". Pode escrever no seu idioma.
2. O agente cria uma aula e exercícios. Eles aparecem na página.
3. Você escreve as respostas nos campos da página.
4. Você clica em **Check my answers**: o agente adiciona a correção e atualiza seu registro de progresso.

Tudo fica salvo em arquivos na pasta `users/<nome>/` do seu computador. Também dá para estudar sem abrir a página web: escreva as respostas no arquivo de exercícios (`exercises/<data>-<tema>.md`, na mesma pasta), depois das setas `→`, e escreva "corrija" para o agente.

Nesta pasta o agente cuida só do inglês. Se você pedir outra coisa, ele sugere com gentileza fazer uma pausa e voltar a estudar mais tarde, ou conversar sobre o mesmo assunto em inglês. As regras estão na seção "English only" do [`AGENTS.md`](AGENTS.md).

Há dois modos: **inglês geral** (assuntos do dia a dia) e **inglês profissional** (entrevistas de emprego, reuniões com clientes, trabalhar em inglês).

## Personalização

Todos os seus dados pessoais ficam na sua pasta `users/<nome>/`, principalmente em `profile.md`. Para mudar o nível, os objetivos ou o idioma das explicações, edite o perfil ou peça ao agente. Não é preciso mexer nos skills.

A pasta `users/` está no `.gitignore`: suas aulas, respostas e progresso não vão parar no repositório.

Como o projeto é feito (pastas, formato dos arquivos, agentes compatíveis): [`PROJECT.md`](PROJECT.md), em inglês.

## Licença

[MIT](LICENSE)
