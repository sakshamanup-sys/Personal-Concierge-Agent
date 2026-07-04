# Secure Personal Media Concierge: Multi-Agent Architecture with MCP Deconstruction

##  Executive Summary
Modern personal devices are flooded with messy, high-volume digital media collections, forcing users to spend countless hours manually sorting assets. This project introduces a secure, autonomous Personal Media Concierge Agent engineered on top of Google's newest `google-genai` engine. 

By separating duties across an Orchestration Supervisor, a Dedicated Security Filtering Layer, and a decoupled Local Model Context Protocol (MCP) Server, the system solves the challenge of smart media organization while preserving local device security boundaries.

##  Course Concept Integration Matrix
| Rubric Requirement | Our Technical Implementation |
| :--- | :--- |
| **Agent / Multi-Agent System (ADK)** | Orchestrates processing via a dual-stage Supervisor-Worker validation cycle. |
| **MCP Server Core Implementation** | Completely decouples operational system tasks from the AI layer into an isolated `LocalVaultMCPServer` engine. |
| **Security Layer Guardrails** | Integrates an upstream validation agent to scan for terminal execution or escape attempts before running loops. |
| **State Retention & Memory Matrix** | Maintains active session files (`session_state.json`) to retain long-term execution telemetry across cycles. |

##  Instant Verification & Local Execution
1. Install project dependencies:
   ```cmd
   pip install google-genai

2.Launch the standard task planner loop:


python agent.py "Scan my vault storage, then transfer any mp3 file you find inside a folder named audio-vault"



3.Run the automated threat security audit to verify injection resistance:

python test_guardrails.py