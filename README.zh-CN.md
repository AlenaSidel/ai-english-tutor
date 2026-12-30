# English Tutor

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md)

一个运行在 AI 智能体（[Claude Code](https://claude.com/claude-code)、Codex 等）里的私人英语老师。它会给你上课、把练习写进文件、批改答案、记录你的错误，并提醒你复习。

## 快速开始

1. 安装以下任一智能体，并登录：[Claude Code](https://claude.com/claude-code)、[Codex](https://developers.openai.com/codex)、[Antigravity](https://antigravity.google)、[Cursor / Grok](https://cursor.com/cli) 或 [Gemini CLI](https://geminicli.com)。
2. 对它说：“如果还没有 Python 3，请安装”。
3. 克隆仓库。
4. 在访达（macOS）或文件资源管理器（Windows）中打开项目文件夹，双击 `English.app`（macOS）或 `English.bat`（Windows），网页会在浏览器中打开。
5. 点击 **Get started**，回答几个问题。之后老师会建议你创建第一节课。
6. 也可以在你习惯使用的智能体应用中启动老师：打开应用，连接项目文件夹，然后输入“我们开始吧”。
7. 如果代码编辑器（例如 VS Code）支持与智能体聊天，也可以在其中使用：安装编辑器和你的智能体扩展，打开项目文件夹，然后在聊天中输入“我们开始吧”。

重启电脑后，需要再次双击 `English.app` 或 `English.bat`。如果装了多个智能体，可在聊天窗口顶部选择。

**不用网页，在终端中使用：**

1. 在项目文件夹中打开终端。
   - macOS：在访达中右键点击文件夹，选择**服务** → **新建位于文件夹位置的终端窗口**。
   - Windows：在文件资源管理器中右键点击文件夹，选择**在终端中打开**。
2. 输入你的智能体命令并按回车：`claude`、`codex`、`agy`（Antigravity）、`grok` 或 `cursor-agent`（Cursor / Grok）、`gemini`。如果找不到命令，请安装该智能体的终端版本。
3. 输入“我们开始吧”。智能体会问几个问题（语言、水平、目标、职业），然后根据模板创建你的文件夹 `users/<名字>/`。
4. 开始学习。请求示例见 [`prompts/en.md`](prompts/en.md)，设置完成后还有你母语版本的 `prompts/<语言代码>.md`。

如果还没有学员文件夹，智能体会在你第一次提出请求时建议先进行设置。

**不用智能体，手动设置：** 创建文件夹 `users/<名字>/`，把 `templates/profile.md` 复制进去，并把 `<!-- … -->` 注释替换成你的信息。其余文件智能体会在第一节课时创建。

```bash
mkdir -p users/anna && cp templates/profile.md users/anna/
```

## 使用方式

1. 你给智能体发一条请求，例如“我想学几个面试常用句型”“批改：……”“复习一下之前的单词”。可以用你的母语写。
2. 智能体创建课程和练习，它们会出现在网页上。
3. 你在网页的输入框里作答。
4. 点击 **Check my answers**，智能体会写出讲评，并更新你的学习进度记录。

所有内容都以文件形式保存在你电脑上的 `users/<名字>/` 文件夹里。不打开网页也可以学习：在练习文件（同一文件夹中的 `exercises/<日期>-<主题>.md`）的箭头 `→` 后面作答，然后给智能体发送“批改”。

在这个文件夹里，智能体只教英语。遇到与英语无关的请求，它会委婉地建议你先休息一下、稍后再学，或者用英语聊聊同一个话题。规则见 [`AGENTS.md`](AGENTS.md) 中的 “English only” 一节。

有两种模式：**通用英语**（日常话题）和**职场英语**（求职面试、客户会议、用英语工作）。

## 个性化

你的所有个人数据都在 `users/<名字>/` 文件夹里，主要在 `profile.md`。想更改水平、目标或讲解语言，编辑个人资料或直接告诉智能体即可，无需修改 skills。

`users/` 文件夹已写入 `.gitignore`：你的课程、答案和进度不会进入仓库。

项目的构成（文件夹、文件格式、支持的智能体）见 [`PROJECT.md`](PROJECT.md)（英文）。

## 许可证

[MIT](LICENSE)
