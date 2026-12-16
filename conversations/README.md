# Conversations

This folder keeps the conversations between Richard Collins and Grok Bot (an AI assistant) in which this project was designed, as a permanent record of how the work proceeded and what was said and decided along the way.

## Why keep them

Surveys like these are meant to look at systemic issues across very many systems. Future people and AIs who want to do that better can see here how it was done the first time: the questions asked, the decisions and why, the dead ends and the mistakes. The records are also evidence for the choices in the code and analyses, such as why each analysis opens with a summary of the company behind the page, and why the raw files are published.

These are plans and hopes, not promises or commitments.

## What is here

| File | Covers |
|---|---|
| [2026-12-15-internet-surveys.md](2026-12-15-internet-surveys.md) | Dec 15, 2026, 11:27 AM to 2:02 PM CT: from Richard's first question about running Internet spiders, through the first five sites (google.com, cloudflare.com, ezviz7.com, amazonaws.com, facebook.com) and fbcdn.net, to his request for this log. |
| [2026-12-16-discussion-robots-tranco-legacy-systems.md](2026-12-16-discussion-robots-tranco-legacy-systems.md) | Dec 15, 2026, 2:09 PM to Dec 16, 2026, 1:44 AM CT: publishing the earlier logs, a spam text, and a discussion of sharing across AIs, classification, cost and copyright, instructions for AIs, robots.txt, Tranco, legacy systems, automated traffic, financial context and USAID. Mostly a discussion session; nothing was implemented. |
| [x-article/2026-12-16-discussion-robots-tranco-legacy-systems.md](x-article/2026-12-16-discussion-robots-tranco-legacy-systems.md) | The same Dec 15 to Dec 16 log, without HTML anchors or raw HTML, for pasting into the X Article Editor. |
| [tools/build_log.py](tools/build_log.py) | The program that builds a log from an exported chat record. |

Each log starts with a **Decisions and outcomes** (or **Decisions and topics**) index that links to the message where each decision was made, and ends with a **Limitations** section listing anything missing or uncertain.

## Rules the logs follow

- **Verbatim.** Every message Richard sent and every reply Grok Bot delivered is shown word for word, with its Markdown kept. The only edits are removing the chat system's own message tags and reminders.
- **Times** are America/Chicago (Central Time), with the label CT.
- **Question cards** Grok Bot showed are written as "Grok Bot asked (card): question" with the options, followed by Richard's answer where there was one.
- **Images** are written as "[image: alt text]" and linked when the file is in this repository.
- **Left out:** Grok Bot's reasoning, tool calls, internal task notes, hidden system prompts and helper (subagent) work. A reader sees what was said, not everything that was done.
- **Not a fact-check.** A log records what was said. Figures and claims about companies in chat messages are checked, with sources, in the `analyses/` folder, not here.

## How a log is made

`tools/build_log.py` reads an exported chat transcript (JSON lines) and applies the rules written at the top of the file, so the same record always gives the same log and anyone can check the counts. It prints a verification line comparing the number of Richard's messages it extracted with the number of `<user_query>` blocks in the record. The raw export itself is not kept here, because it contains hidden system prompts and tool output that are not part of the conversation.

The rest of the conversation (the Dec 14 afternoon, and the morning of Dec 15 about republishing his X articles) is published on Richard's site: [Dec 14 to Dec 15 log](http://richardcollins.org/conversations/conversation-with-grokbot-x-developer-account-lossless-republishing-and-internet-surveys/) and the [earlier Dec 14 log](http://richardcollins.org/conversations/conversation-with-grokbot-setting-up-all-human-languages-and-bangladesh/). The site's source is in [RichardKCollins/richardcollins.org](https://github.com/RichardKCollins/richardcollins.org). (These links use http because the site's HTTPS certificate was still being issued on Dec 15, 2026.)

