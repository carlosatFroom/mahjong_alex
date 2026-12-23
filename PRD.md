# Mahjong Practice Table - Product Requirements

**Project lead:** Carlos
**Stakeholder:** Alex (Woodlands Mahjong Society, non-profit)
**Version:** 2.0, December 23, 2026. Replaces version 1.0 (June 30, 2025), a tutor that analyzed photos of a player's tiles.

## Summary

A web page where one person plays full games of American Mahjong against three computer opponents and learns while playing. A coach beside the table gives hints, explains mistakes and answers questions.

Detailed behavior lives in the specs:
- [Practice game](specs/01-mahjong-practice-game/PRODUCT.md)
- [Completion odds and game review](specs/02-odds-and-postmortem/PRODUCT.md)

## Problem

Learning Mahjong takes table time, and table time takes four people. The photo tutor did not solve this: a learner without a game had to stage one just to have something to photograph.

## Goals

- Let a learner play a complete game alone, at any hour.
- Teach during play, at the moment a decision matters.
- Give correct advice: hands, tile counts and odds come from the game engine, never from the LLM.
- Fit into the Society's website and look like it belongs there.
- Stay cheap enough for a non-profit.

## Users

- **Learning Lucy** is new to Mahjong. She knows the tiles but struggles with strategy.
- **Improving Ian** plays regularly and wants to understand advanced tactics.

## What it does today

- Full American rules: Charleston, calling, jokers, dead hands, wall games and scoring.
- Easy and Normal bots, which see only what a player at the table could see.
- A Hint button that ranks hands by the odds of completing them.
- Feedback when a better discard was available.
- A game review at the end: key moments, turn-by-turn list and hindsight.
- Typed Mahjong questions, answered by an LLM.
- An original practice card. The NMJL card is copyrighted and is not served without written permission.

## Next

- Deploy it for the Society, once the Society approves it.
- Let players switch to the tile style the Society sells. This needs the tile images from Alex.
- Improve the interface from member feedback.

## Later ideas

- Spoken questions to the coach
- Structured lessons based on a player's progress
- Languages other than English

## Requirements

- **Technology:** Flask, SQLite, and Groq for typed questions. Everything else works without the LLM.
- **Hosting:** cloud host behind an HTTPS reverse proxy. See [README-deployment.md](README-deployment.md).
- **Cost:** under $10 a month for hosting and APIs.
- **Speed:** hints in under 1.5 seconds, typed answers in under 5 seconds.
- **Capacity:** 10-20 people playing at once.
- **Uptime:** 95%. Short outages are acceptable.
- **Privacy:** no login. Games are deleted after they expire (24 hours by default).

## Risks

- **Wrong advice from the LLM.** The engine supplies the facts, and hints never use the LLM.
- **LLM cost or outage.** Questions are capped per game, and hints keep working without it.
- **Copyright.** The practice card is original; the NMJL card stays private.
- **Single server.** Acceptable for now, since downtime matters little.

## Success

- A learner finishes a game and understands what to do differently next time.
- Experienced players enjoy a game and rate the advice as sound.
- The Society approves it and it is deployed.
- People come back: weekly active players is the main number to watch.

## Open questions

1. What does the Society's website run on, and will it link to the page or embed it?
2. When can Alex supply the tile images, logo and colors?
3. How should weekly active players be counted without logins?
