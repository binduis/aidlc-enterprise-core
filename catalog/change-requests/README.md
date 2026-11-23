---
id: doc:catalog-change-requests-index
type: domain
status: IMPLEMENTED
owner_agent: principal-architect
upstream_refs: []
downstream_services: []
last_verified: 2026-11-23
---

# Change Requests (`catalog/change-requests/`)

## Table of Contents
- [1. Folder Convention](#1-folder-convention)
- [2. Standard CR Document Suite](#2-standard-cr-document-suite)

## 1. Folder Convention
Every Change Request (CR) is stored in its own self-contained folder under:
`catalog/change-requests/<CR-ID>-<slug>/`

## 2. Standard CR Document Suite
- `01-PRD.md` — Product Requirements Document *(Mandatory)*
- `02-BRD.md` — Business Requirements Document *(or `02-FRS.md` for external client sign-off)*
- `03-SDD.md` — Solution Design Document *(Overall + Microservice-Level Updates)*
- `04-HLE.md` — High-Level Effort Estimate *(Non-technical, 1:1 aligned to BRD/FRS)*
- `05-WBS.md` — Work Breakdown Structure *(Microservice BE, UI FE, Dev Lead tasks + AI Context Packs)*
- `06-Executive-Solution-Deck.md` — Executive Solution Deck *(Slide-ready business briefing)*
- `07-Solution-Proposal.md` — Solution-Proposal *(Client/leadership technical & commercial proposal)*
