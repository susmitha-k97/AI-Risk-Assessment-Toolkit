# Project Scope and Research Plan

## Problem
Teams deploying AI chatbots may lack a simple, repeatable way to review basic governance, privacy, access-control, prompt-safety, tool-security, monitoring, and testing controls.

## Objective
Develop a lightweight, transparent checklist tool that helps a reviewer record control status, prioritize gaps, and export a sample assessment report.

## Research questions
1. Can a structured checklist produce a repeatable summary of self-reported AI chatbot security controls?
2. How does the scoring method distinguish complete, partial, and missing controls?
3. What limitations arise when a checklist score is used without independent evidence or expert review?

## Method
A rule-based scoring engine assigns 0, 1, or 2 risk points to Yes, Partially, and No responses. Not-applicable controls are excluded. Scores are normalized to 0–100 and grouped into Low, Medium, and High bands. Category summaries and gap-based recommendations are generated.

## Evaluation plan
Use three synthetic profiles: all controls implemented, mixed implementation, and no controls implemented. Confirm expected score boundaries with unit tests. Report observed outputs exactly; do not present synthetic profiles as real organizations or user studies.

## Limitations
Self-reported answers can be inaccurate; weights and bands are heuristic; mappings are indicative rather than a formal framework crosswalk; the tool does not test a live chatbot or prove vulnerability absence.
